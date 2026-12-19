use polars::prelude::*;
use polars_plan::dsl::Expr;

use crate::core::{Function, MetricSpace, StabilityMap, Transformation};
use crate::domains::{ExprDomain, OuterMetric, WildExprDomain};
use crate::error::*;
use crate::metrics::MicrodataMetric;

use super::StableExpr;

#[cfg(test)]
mod test;

/// Make a Transformation that returns a `strptime` expression.
///
/// # Arguments
/// * `input_domain` - Expr domain
/// * `input_metric` - The metric under which neighboring LazyFrames are compared
/// * `expr` - The str.strptime expression
pub fn make_expr_strptime<M: OuterMetric>(
    input_domain: WildExprDomain,
    input_metric: M,
    expr: Expr,
) -> Fallible<Transformation<WildExprDomain, M, ExprDomain, M>>
where
    M::InnerMetric: MicrodataMetric,
    M::Distance: Clone,
    (WildExprDomain, M): MetricSpace,
    (ExprDomain, M): MetricSpace,
    Expr: StableExpr<M, M>,
{
    let Expr::Function {
        input: inputs,
        function: FunctionExpr::StringExpr(StringFunction::Strptime(to_type, mut strptime_options)),
        ..
    } = expr
    else {
        return fallible!(MakeTransformation, "expected str.strptime expression");
    };

    let to_type_lit = (to_type.as_literal())
        .ok_or_else(|| err!(MakeTransformation, "output type must be a literal"))?;

    let Ok([input, _]) = <&[_; 2]>::try_from(inputs.as_slice()) else {
        return fallible!(
            MakeTransformation,
            "str.strptime must have two arguments, found {}",
            inputs.len()
        );
    };

    let t_prior = input.clone().make_stable(input_domain, input_metric)?;
    let (middle_domain, middle_metric) = t_prior.output_space();

    if strptime_options.format.is_none() {
        return fallible!(
            MakeTransformation,
            "format must be specified; otherwise Polars will attempt to infer the format from the data, resulting in an unstable transformation"
        );
    }

    if matches!(to_type_lit, DataType::Time) && !strptime_options.exact {
        return fallible!(
            MakeTransformation,
            "non-exact not implemented for Time data type"
        );
    }

    // Strict casting makes the transformation unstable: errors tell you things about private data.
    // Could throw an error if strict, but it is the default, so for ease-of-use it is forced to be non-strict.
    // It is also ok for overflow to wraparound (but may be undesirable for users).
    strptime_options.strict = false;

    // Timezone-aware parsing is unsupported, so ambiguity is irrelevant.
    let ambiguous = lit("null");

    let mut output_domain = middle_domain.clone();
    let series_domain = &mut output_domain.column;

    // check input and output types
    if series_domain.dtype() != DataType::String {
        return fallible!(
            MakeTransformation,
            "str.strptime input dtype must be String, found {}",
            series_domain.dtype()
        );
    }

    match to_type_lit {
        DataType::Datetime(TimeUnit::Nanoseconds, _) => {
            // Nanoseconds are not supported due to this issue:
            // https://github.com/pola-rs/polars/issues/19928
            return fallible!(
                MakeMeasurement,
                "Nanoseconds are not currently supported due to potential panics when parsing inputs. Please open an issue on the OpenDP repository if you would find this functionality useful. Otherwise, consider parsing into micro- or millisecond datetimes instead."
            );
        }
        // Localizing a parsed datetime can raise on nonexistent wall-clock
        // times (DST gaps), even with strict=false.
        DataType::Datetime(_, Some(_)) => {
            return fallible!(
                MakeTransformation,
                "str.strptime does not support timezone-aware Datetime output because localization may fail depending on private data"
            );
        }
        DataType::Time
        | DataType::Date
        | DataType::Datetime(TimeUnit::Microseconds | TimeUnit::Milliseconds, None) => {}
        _ => {
            return fallible!(
                MakeTransformation,
                "str.strptime output dtype must be Time, Date, or timezone-naive micro- or milli-second Datetime, found {}",
                to_type_lit
            );
        }
    }

    // Polars 0.52 (predating https://github.com/pola-rs/polars/pull/28388) can panic with
    // slice-bounds errors when parsing short inputs with %B and exact=true, even when strict=false.
    // Remove this restriction once OpenDP upgrades to a Polars version containing that fix.
    if strptime_options.exact
        && matches!(
            to_type_lit,
            DataType::Date
                | DataType::Datetime(TimeUnit::Microseconds | TimeUnit::Milliseconds, None)
        )
        && strptime_options
            .format
            .as_deref()
            .is_some_and(format_uses_full_month)
    {
        return fallible!(
            MakeTransformation,
            "str.strptime with exact=true and the %B format directive is not currently supported for Date or timezone-naive Datetime output due to a potential panic in Polars; use exact=false instead"
        );
    }

    // Polars infers a UTC timezone when the format contains an offset (e.g.
    // %z), even when the requested dtype has no timezone. Reject such formats
    // rather than certify a different dtype or execute timezone-aware parsing.
    let inferred_dtype = col(series_domain.name.clone())
        .str()
        .strptime(to_type.clone(), strptime_options.clone(), ambiguous.clone())
        .to_field(&Schema::from_iter([Field::new(
            series_domain.name.clone(),
            DataType::String,
        )]))?
        .dtype;
    if inferred_dtype != *to_type_lit {
        return fallible!(
            MakeTransformation,
            "str.strptime inferred output dtype {} differs from the requested {}. Timezone-aware parsing is not supported.",
            inferred_dtype,
            to_type_lit
        );
    }

    series_domain.set_dtype(to_type_lit.clone())?;
    series_domain.nullable = true;

    t_prior
        >> Transformation::new(
            middle_domain.clone(),
            middle_metric.clone(),
            output_domain,
            middle_metric,
            Function::then_expr(move |expr| {
                expr.str()
                    .strptime(to_type.clone(), strptime_options.clone(), ambiguous.clone())
            }),
            StabilityMap::new(Clone::clone),
        )?
}

fn format_uses_full_month(format: &str) -> bool {
    let mut bytes = format.bytes();
    while let Some(b) = bytes.next() {
        if b == b'%' {
            match bytes.next() {
                Some(b'%') => continue,
                Some(b'B') => return true,
                Some(_) | None => continue,
            }
        }
    }
    false
}
