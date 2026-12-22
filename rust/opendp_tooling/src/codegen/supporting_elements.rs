use crate::{
    AssociatedOwner, GenericRole, SupportingElementParam, SupportingElements, TypeExpr,
    bootstrap::docstring::syn_type_to_type_expr,
};

const PYTHON_TYPE_LINKS: &[(&str, &str)] = &[
    // Domain constructors
    (
        "AtomDomain",
        ":py:func:`AtomDomain <opendp.domains.atom_domain>`",
    ),
    (
        "VectorDomain",
        ":py:func:`VectorDomain <opendp.domains.vector_domain>`",
    ),
    (
        "OptionDomain",
        ":py:func:`OptionDomain <opendp.domains.option_domain>`",
    ),
    (
        "LazyFrameDomain",
        ":py:func:`LazyFrameDomain <opendp.domains.lazyframe_domain>`",
    ),
    (
        "MapDomain",
        ":py:func:`MapDomain <opendp.domains.map_domain>`",
    ),
    (
        "BitVectorDomain",
        ":py:func:`BitVectorDomain <opendp.domains.bitvector_domain>`",
    ),
    (
        "WildExprDomain",
        ":py:func:`WildExprDomain <opendp.domains.wild_expr_domain>`",
    ),
    (
        "SeriesDomain",
        ":py:func:`SeriesDomain <opendp.domains.series_domain>`",
    ),
    (
        "ArrayDomain",
        ":py:func:`ArrayDomain <opendp.domains.array_domain>`",
    ),
    (
        "CategoricalDomain",
        ":py:func:`CategoricalDomain <opendp.domains.categorical_domain>`",
    ),
    (
        "DatetimeDomain",
        ":py:func:`DatetimeDomain <opendp.domains.datetime_domain>`",
    ),
    (
        "EnumDomain",
        ":py:func:`EnumDomain <opendp.domains.enum_domain>`",
    ),
    (
        "ExtrinsicDomain",
        ":py:func:`ExtrinsicDomain <opendp.domains.user_domain>`",
    ),
    // Metric constructors
    (
        "AbsoluteDistance",
        ":py:func:`AbsoluteDistance <opendp.metrics.absolute_distance>`",
    ),
    (
        "SymmetricDistance",
        ":py:func:`SymmetricDistance <opendp.metrics.symmetric_distance>`",
    ),
    (
        "ChangeOneDistance",
        ":py:func:`ChangeOneDistance <opendp.metrics.change_one_distance>`",
    ),
    (
        "DiscreteDistance",
        ":py:func:`DiscreteDistance <opendp.metrics.discrete_distance>`",
    ),
    (
        "LInfDistance",
        ":py:func:`LInfDistance <opendp.metrics.linf_distance>`",
    ),
    (
        "L01InfDistance",
        ":py:func:`L01InfDistance <opendp.metrics.l01inf_distance>`",
    ),
    (
        "InsertDeleteDistance",
        ":py:func:`InsertDeleteDistance <opendp.metrics.insert_delete_distance>`",
    ),
    (
        "HammingDistance",
        ":py:func:`HammingDistance <opendp.metrics.hamming_distance>`",
    ),
    (
        "L1Distance",
        ":py:func:`L1Distance <opendp.metrics.l1_distance>`",
    ),
    (
        "L2Distance",
        ":py:func:`L2Distance <opendp.metrics.l2_distance>`",
    ),
    (
        "L02InfDistance",
        ":py:func:`L02InfDistance <opendp.metrics.l02inf_distance>`",
    ),
    (
        "FrameDistance",
        ":py:func:`FrameDistance <opendp.metrics.frame_distance>`",
    ),
    (
        "SymmetricIdDistance",
        ":py:func:`SymmetricIdDistance <opendp.metrics.symmetric_id_distance>`",
    ),
    (
        "ChangeOneIdDistance",
        ":py:func:`ChangeOneIdDistance <opendp.metrics.change_one_id_distance>`",
    ),
    (
        "ExtrinsicDistance",
        ":py:func:`ExtrinsicDistance <opendp.metrics.user_distance>`",
    ),
    // Measure constructors
    (
        "MaxDivergence",
        ":py:func:`MaxDivergence <opendp.measures.max_divergence>`",
    ),
    (
        "Approximate",
        ":py:func:`Approximate <opendp.measures.approximate>`",
    ),
    (
        "ZeroConcentratedDivergence",
        ":py:func:`ZeroConcentratedDivergence <opendp.measures.zero_concentrated_divergence>`",
    ),
    (
        "SmoothedMaxDivergence",
        ":py:func:`SmoothedMaxDivergence <opendp.measures.smoothed_max_divergence>`",
    ),
    (
        "FixedSmoothedMaxDivergence",
        ":py:func:`FixedSmoothedMaxDivergence <opendp.measures.fixed_smoothed_max_divergence>`",
    ),
    (
        "RenyiDivergence",
        ":py:func:`RenyiDivergence <opendp.measures.renyi_divergence>`",
    ),
    (
        "ExtrinsicDivergence",
        ":py:func:`ExtrinsicDivergence <opendp.measures.user_divergence>`",
    ),
    // Python classes
    ("AnyDomain", ":py:class:`~opendp.mod.Domain`"),
    ("AnyMetric", ":py:class:`~opendp.mod.Metric`"),
    ("AnyMeasure", ":py:class:`~opendp.mod.Measure`"),
    ("Measurement", ":py:class:`~opendp.mod.Measurement`"),
    ("Transformation", ":py:class:`~opendp.mod.Transformation`"),
    ("Odometer", ":py:class:`~opendp.mod.Odometer`"),
    ("Function", ":py:class:`~opendp.mod.Function`"),
    ("Queryable", ":py:class:`~opendp.mod.Queryable`"),
    (
        "OdometerQueryable",
        ":py:class:`~opendp.mod.OdometerQueryable`",
    ),
    ("PrivacyProfile", ":py:class:`~opendp.mod.PrivacyProfile`"),
    ("OnceFrame", ":py:class:`~opendp.extras.polars.OnceFrame`"),
];

fn lookup_python_type_link(segments: &[String]) -> Option<&'static str> {
    if segments.len() != 1 {
        return None;
    }
    let name = segments[0].as_str();
    PYTHON_TYPE_LINKS
        .iter()
        .find_map(|(k, v)| (*k == name).then_some(*v))
}

fn type_expr_has_python_link(ty: &TypeExpr) -> bool {
    match ty {
        TypeExpr::Path { segments, args } => {
            lookup_python_type_link(segments).is_some()
                || args.iter().any(type_expr_has_python_link)
        }
        TypeExpr::Tuple(elems) => elems.iter().any(type_expr_has_python_link),
        TypeExpr::Other(_) => false,
    }
}

pub(crate) fn render_python_type_expr(ty: &TypeExpr) -> String {
    if !type_expr_has_python_link(ty) {
        return format!("``{}``", ty.to_plain_string());
    }

    match ty {
        TypeExpr::Path { segments, args } => {
            let head = lookup_python_type_link(segments)
                .map(str::to_string)
                .unwrap_or_else(|| format!("``{}``", segments.join("::")));
            if args.is_empty() {
                head
            } else {
                let rendered_args = args
                    .iter()
                    .map(render_python_type_expr)
                    .collect::<Vec<_>>()
                    .join(", ");
                format!("{head}\\ <{rendered_args}>")
            }
        }
        TypeExpr::Tuple(elems) => {
            if elems.len() == 1 {
                format!("({},)", render_python_type_expr(&elems[0]))
            } else {
                let rendered = elems
                    .iter()
                    .map(render_python_type_expr)
                    .collect::<Vec<_>>()
                    .join(", ");
                format!("({rendered})")
            }
        }
        TypeExpr::Other(raw) => format!("``{raw}``"),
    }
}

pub(crate) fn render_python_supporting_elements(se: &SupportingElements) -> String {
    let max_label_len = se.elements.iter().map(|e| e.label.len()).max().unwrap_or(0);

    let mut sections = Vec::new();

    let elem_lines = se
        .elements
        .iter()
        .map(|elem| {
            let pad = " ".repeat(max_label_len - elem.label.len() + 1);
            format!("* {}{pad}{}", elem.label, render_python_type_expr(&elem.ty))
        })
        .collect::<Vec<_>>()
        .join("\n");

    sections.push(format!("**Supporting Elements:**\n\n{elem_lines}"));

    if !se.params.is_empty() {
        let param_lines = se
            .params
            .iter()
            .map(render_python_param_line)
            .collect::<Vec<_>>()
            .join("\n");
        sections.push(format!(
            "Where (see :ref:`Typing <typing-user-guide>`):\n\n{param_lines}"
        ));
    }

    sections.join("\n\n")
}

fn render_python_param_line(param: &SupportingElementParam) -> String {
    let badge = render_python_badge(param);
    let description = param
        .description
        .as_deref()
        .map(str::trim)
        .filter(|s| !s.is_empty())
        .map(markdown_inline_to_rst)
        .unwrap_or_else(|| fallback_python_param_description(param));
    format!("* ``{}``{badge}: {description}", param.name)
}

fn render_python_badge(param: &SupportingElementParam) -> String {
    let role_class = match param.role {
        GenericRole::Domain => Some(":py:class:`~opendp.mod.Domain`"),
        GenericRole::Metric => Some(":py:class:`~opendp.mod.Metric`"),
        GenericRole::Measure => Some(":py:class:`~opendp.mod.Measure`"),
        GenericRole::DataType => {
            return if param.is_exposed {
                " (parameter)".to_string()
            } else {
                String::new()
            };
        }
        GenericRole::Associated { .. } => return String::new(),
    };

    match (role_class, param.is_exposed) {
        (Some(cls), true) => format!(" ({cls}, parameter)"),
        (Some(cls), false) => format!(" ({cls})"),
        _ => String::new(),
    }
}

fn fallback_python_param_description(param: &SupportingElementParam) -> String {
    if let Some((base, assoc)) = param.name.split_once("::") {
        return match assoc {
            "Carrier" => format!(
                "Carrier type of ``{base}`` (see :py:attr:`Domain.carrier_type <opendp.mod.Domain.carrier_type>`)."
            ),
            "Distance" => match param.role {
                GenericRole::Associated {
                    owner: Some(AssociatedOwner::Metric),
                } => format!(
                    "Distance type of ``{base}`` (see :py:attr:`Metric.distance_type <opendp.mod.Metric.distance_type>`)."
                ),
                GenericRole::Associated {
                    owner: Some(AssociatedOwner::Measure),
                } => format!(
                    "Distance type of ``{base}`` (see :py:attr:`Measure.distance_type <opendp.mod.Measure.distance_type>`)."
                ),
                _ => format!("Distance type of ``{base}``."),
            },
            "Imputed" => format!("Non-null atomic type of ``{base}``."),
            "OrderedMetric" => format!("Ordered counterpart of ``{base}``."),
            "UnorderedMetric" => format!("Unordered counterpart of ``{base}``."),
            "UnboundedMetric" => format!("Unbounded counterpart of ``{base}``."),
            "Item" => format!("Element type of ``{base}``."),
            other => format!("Associated type ``{other}`` of ``{base}``."),
        };
    }

    fallback_simple_param_description(&param.name, param.role).to_string()
}

fn fallback_simple_param_description(name: &str, role: GenericRole) -> &'static str {
    match name {
        "DI" => "Input Domain.",
        "DO" => "Output Domain.",
        "D" => "Domain.",
        "DIA" => "Atomic Input Domain.",
        "DOA" => "Atomic Output Domain.",
        "DK" => "Key Domain.",
        "DV" => "Value Domain.",
        "MI" => "Input Metric.",
        "M" => "Metric.",
        "MO" => match role {
            GenericRole::Measure => "Output Measure.",
            GenericRole::Metric => "Output Metric.",
            _ => "Output Metric or Measure.",
        },
        "TI" => "Input Type.",
        "TO" => "Output Type.",
        "T" => "Data Type.",
        "TA" => "Atomic Type.",
        "TIA" => "Atomic Input Type.",
        "TOA" => "Atomic Output Type.",
        "TK" => "Key Type.",
        "TV" => "Value Type.",
        "K" => "Key Type.",
        "CI" => "Count Type.",
        "Q" => "Query Type.",
        "A" => "Answer Type.",
        "S" => "Summation algorithm.",
        _ => match role {
            GenericRole::Domain => "Domain type parameter.",
            GenericRole::Metric => "Metric type parameter.",
            GenericRole::Measure => "Measure type parameter.",
            GenericRole::DataType | GenericRole::Associated { .. } => "Type parameter.",
        },
    }
}

fn normalize_inline_whitespace(text: &str) -> String {
    text.lines()
        .map(str::trim)
        .filter(|line| !line.is_empty())
        .collect::<Vec<_>>()
        .join(" ")
}

fn is_rst_opening_boundary(c: char) -> bool {
    c.is_whitespace() || matches!(c, '-' | ':' | '/' | '\'' | '"' | '<' | '(' | '[' | '{')
}

fn is_rst_closing_boundary(c: char) -> bool {
    c.is_whitespace()
        || matches!(
            c,
            '-' | '.'
                | ','
                | ':'
                | ';'
                | '!'
                | '?'
                | '\\'
                | '/'
                | '\''
                | '"'
                | ')'
                | ']'
                | '}'
                | '>'
        )
}

pub(crate) fn markdown_inline_to_rst(text: &str) -> String {
    let normalized = normalize_inline_whitespace(text);
    let mut out = String::with_capacity(normalized.len());
    let bytes = normalized.as_bytes();
    let mut i = 0;

    while i < bytes.len() {
        if bytes[i] == b'`' {
            let is_double = i + 1 < bytes.len() && bytes[i + 1] == b'`';
            if is_double {
                if let Some(rel_end) = normalized[i + 2..].find("``") {
                    let inner = &normalized[i + 2..i + 2 + rel_end];
                    let after_idx = i + 2 + rel_end + 2;
                    if !inner.is_empty() {
                        let replacement = format!("``{inner}``");
                        push_rst_inline(&mut out, &replacement, &normalized[after_idx..]);
                    }
                    i = after_idx;
                    continue;
                }
            } else if let Some(rel_end) = normalized[i + 1..].find('`') {
                let inner = &normalized[i + 1..i + 1 + rel_end];
                let after_idx = i + 1 + rel_end + 1;
                if !inner.is_empty() {
                    let replacement = syn::parse_str::<syn::Type>(inner)
                        .ok()
                        .map(|ty| syn_type_to_type_expr(&ty))
                        .filter(type_expr_has_python_link)
                        .map(|expr| render_python_type_expr(&expr))
                        .unwrap_or_else(|| format!("``{inner}``"));
                    push_rst_inline(&mut out, &replacement, &normalized[after_idx..]);
                    i = after_idx;
                    continue;
                }
            }
        }

        let ch = normalized[i..].chars().next().unwrap();
        out.push(ch);
        i += ch.len_utf8();
    }

    out
}

fn push_rst_inline(out: &mut String, replacement: &str, trailing: &str) {
    if (replacement.starts_with('`') || replacement.starts_with(':'))
        && out
            .chars()
            .last()
            .is_some_and(|prev| !is_rst_opening_boundary(prev))
    {
        out.push_str("\\ ");
    }

    out.push_str(replacement);

    if replacement.ends_with('`')
        && trailing
            .chars()
            .next()
            .is_some_and(|next| !is_rst_closing_boundary(next))
    {
        out.push_str("\\ ");
    }
}

pub(crate) fn render_r_supporting_elements(se: &SupportingElements) -> String {
    let max_label_len = se.elements.iter().map(|e| e.label.len()).max().unwrap_or(0);

    let mut sections = Vec::new();

    let elem_lines = se
        .elements
        .iter()
        .map(|elem| {
            let pad = " ".repeat(max_label_len - elem.label.len() + 1);
            format!("* {}{pad}`{}`", elem.label, elem.ty.to_plain_string())
        })
        .collect::<Vec<_>>()
        .join("\n");

    sections.push(format!("**Supporting Elements:**\n\n{elem_lines}"));

    if !se.params.is_empty() {
        let param_lines = se
            .params
            .iter()
            .map(render_r_param_line)
            .collect::<Vec<_>>()
            .join("\n");
        sections.push(format!("Where:\n\n{param_lines}"));
    }

    sections.join("\n\n")
}

fn render_r_param_line(param: &SupportingElementParam) -> String {
    let badge = render_r_badge(param);
    let description = param
        .description
        .as_deref()
        .map(str::trim)
        .filter(|s| !s.is_empty())
        .map(normalize_inline_whitespace)
        .unwrap_or_else(|| fallback_r_param_description(param));
    format!("* `{}`{badge}: {description}", param.name)
}

fn render_r_badge(param: &SupportingElementParam) -> &'static str {
    match (param.role, param.is_exposed) {
        (GenericRole::Domain, true) => " (Domain, parameter)",
        (GenericRole::Domain, false) => " (Domain)",
        (GenericRole::Metric, true) => " (Metric, parameter)",
        (GenericRole::Metric, false) => " (Metric)",
        (GenericRole::Measure, true) => " (Measure, parameter)",
        (GenericRole::Measure, false) => " (Measure)",
        (GenericRole::DataType, true) => " (parameter)",
        (GenericRole::DataType, false) | (GenericRole::Associated { .. }, _) => "",
    }
}

fn fallback_r_param_description(param: &SupportingElementParam) -> String {
    if let Some((base, assoc)) = param.name.split_once("::") {
        return match assoc {
            "Carrier" => format!("Carrier type of `{base}`."),
            "Distance" => format!("Distance type of `{base}`."),
            "Imputed" => format!("Non-null atomic type of `{base}`."),
            "OrderedMetric" => format!("Ordered counterpart of `{base}`."),
            "UnorderedMetric" => format!("Unordered counterpart of `{base}`."),
            "UnboundedMetric" => format!("Unbounded counterpart of `{base}`."),
            "Item" => format!("Element type of `{base}`."),
            other => format!("Associated type `{other}` of `{base}`."),
        };
    }

    fallback_simple_param_description(&param.name, param.role).to_string()
}
