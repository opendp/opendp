use std::str::FromStr;

use chrono::NaiveTime;

use crate::domains::{AtomDomain, LazyFrameDomain, SeriesDomain};
use crate::error::ErrorVariant;
use crate::metrics::{FrameDistance, SymmetricDistance};
use crate::transformations::make_stable_lazyframe;

use super::*;

#[test]
fn test_make_expr_strptime() -> Fallible<()> {
    let lf_domain = LazyFrameDomain::new(vec![
        SeriesDomain::new("time", AtomDomain::<String>::default()),
        SeriesDomain::new("datetime", AtomDomain::<String>::default()),
        SeriesDomain::new("date", AtomDomain::<String>::default()),
    ])?;
    let lf = df!(
        "time" => &["00:00:00", "30:00:00", "00:00:80", "-10:00:00"],
        "datetime" => &["2000-01-01 00:00:00", "2000-13-01 00:00:00", "2000-01-40 00:00:00", "2000-13-01 00:00:80"],
        "date" => &["+10000-01-01", "2000-13-01", "2000-01-40", "2000-13-40"]
    )?
    .lazy();

    let casted = lf.clone().with_columns([
        col("time").str().strptime(
            DataType::Time,
            StrptimeOptions {
                format: Some("%H:%M:%S".into()),
                strict: false,
                exact: true,
                cache: true,
            },
            lit("null"),
        ),
        col("datetime").str().strptime(
            DataType::Datetime(TimeUnit::Milliseconds, None),
            StrptimeOptions {
                format: Some("%Y-%m-%d %H:%M:%S".into()),
                strict: false,
                exact: false,
                cache: true,
            },
            lit("null"),
        ),
        col("date").str().strptime(
            DataType::Date,
            StrptimeOptions {
                format: Some("%Y-%m-%d".into()),
                strict: false,
                exact: false,
                cache: true,
            },
            lit("null"),
        ),
    ]);
    let t_casted = make_stable_lazyframe(lf_domain, FrameDistance(SymmetricDistance), casted)?;

    let observed = t_casted.invoke(&lf)?.collect()?;
    let expected = r#"shape: (4, 3)
┌──────────┬─────────────────────┬──────────────┐
│ time     ┆ datetime            ┆ date         │
│ ---      ┆ ---                 ┆ ---          │
│ time     ┆ datetime[ms]        ┆ date         │
╞══════════╪═════════════════════╪══════════════╡
│ 00:00:00 ┆ 2000-01-01 00:00:00 ┆ +10000-01-01 │
│ null     ┆ null                ┆ null         │
│ null     ┆ null                ┆ null         │
│ null     ┆ null                ┆ null         │
└──────────┴─────────────────────┴──────────────┘"#;
    assert_eq!(format!("{:?}", observed), expected);
    Ok(())
}

#[test]
fn test_strptime_datetime_edge() -> Fallible<()> {
    // this is the boundary between an acceptable and unacceptable datetime in milliseconds
    let lf = df!("datetime" => &[
        "+262142-01-01T00:00:00Z",
        "+262143-01-01T00:00:00Z",
    ])?
    .lazy()
    .with_column(
        col("datetime")
            .str()
            .strptime(
                DataType::Datetime(TimeUnit::Milliseconds, None),
                StrptimeOptions {
                    format: Some("%Y-%m-%dT%H:%M:%SZ".into()),
                    strict: false,
                    exact: true,
                    cache: true,
                },
                lit("null"),
            )
            .is_null(),
    );

    assert_eq!(lf.collect()?, df!["datetime" => [false, true]]?);

    Ok(())
}

#[test]
fn test_strptime_time_ignore_bad_date() -> Fallible<()> {
    // check that invalid dates that could overflow/panic are ignored
    //                     nano overflow        ,  milli overflow
    let lf = df!("t" => &["2300-01-01T00:00:00Z", "+262142-01-01T01:02:03Z"])?
        .lazy()
        .with_column(col("t").str().strptime(
            DataType::Time,
            StrptimeOptions {
                format: Some("%Y-%m-%dT%H:%M:%SZ".into()),
                strict: false,
                exact: true,
                cache: true,
            },
            lit("null"),
        ));

    let expected_data = vec!["00:00:00", "01:02:03"]
        .into_iter()
        .map(|s| NaiveTime::from_str(s).unwrap())
        .collect::<Vec<_>>();
    let expected = df!["t" => expected_data]?;
    assert_eq!(lf.collect()?, expected);

    Ok(())
}

#[test]
fn test_strptime_nano_panic() -> Fallible<()> {
    let closure = || {
        df!("d" => &["2300-01-01T00:00:00Z".to_string()])?
            .lazy()
            .with_column(col("d").str().strptime(
                DataType::Datetime(TimeUnit::Nanoseconds, None),
                StrptimeOptions {
                    format: Some("%Y-%m-%dT%H:%M:%SZ".into()),
                    strict: false,
                    exact: true,
                    cache: true,
                },
                lit("null"),
            ))
            .collect()
    };

    if std::panic::catch_unwind(closure).is_ok() {
        // This panic will be raised if Polars nanosecond parsing stops panicking.
        // See https://github.com/pola-rs/polars/issues/19928
        // If Polars stops panicking (this panic is raised), consider allowing nanosecond datetimes.
        panic!("expected polars to panic")
    }
    Ok(())
}

#[test]
fn test_strptime_rejects_timezone_aware_parsing() -> Fallible<()> {
    let domain = LazyFrameDomain::new(vec![SeriesDomain::new(
        "timestamp",
        AtomDomain::<String>::default(),
    )])?;
    let data = df!("timestamp" => ["2021-03-28 01:30", "2021-03-28 02:30"])?.lazy();

    // Polars raises on a nonexistent local time during DST transitions,
    // even with strict=false and ambiguous="null".
    let local_tz = DataType::Datetime(
        TimeUnit::Microseconds,
        TimeZone::opt_try_new(Some("Europe/Warsaw"))?,
    );
    let cases = [
        (local_tz, "%Y-%m-%d %H:%M"),
        // The format itself can infer UTC despite an unspecified timezone.
        (
            DataType::Datetime(TimeUnit::Microseconds, None),
            "%Y-%m-%d %H:%M:%S%z",
        ),
        (DataType::Datetime(TimeUnit::Milliseconds, None), "%+"),
    ];
    for (dtype, format) in cases {
        let expr = col("timestamp").str().strptime(
            dtype,
            StrptimeOptions {
                format: Some(format.into()),
                strict: false,
                exact: true,
                cache: true,
            },
            lit("null"),
        );
        assert!(
            make_stable_lazyframe(
                domain.clone(),
                FrameDistance(SymmetricDistance),
                data.clone().select([expr]),
            )
            .is_err(),
            "unexpectedly accepted timezone-aware parsing with format {format}"
        );
    }
    Ok(())
}

#[test]
fn test_strptime_naive_datetime_remains_supported() -> Fallible<()> {
    let domain = LazyFrameDomain::new(vec![SeriesDomain::new(
        "timestamp",
        AtomDomain::<String>::default(),
    )])?;
    let data = df!("timestamp" => ["2021-03-28 02:30", "invalid"])?.lazy();
    let expr = col("timestamp").str().strptime(
        DataType::Datetime(TimeUnit::Microseconds, None),
        StrptimeOptions {
            format: Some("%Y-%m-%d %H:%M".into()),
            strict: false,
            exact: true,
            cache: true,
        },
        lit("null"),
    );
    let t = make_stable_lazyframe(
        domain,
        FrameDistance(SymmetricDistance),
        data.clone().select([expr]),
    )?;
    let out = t.invoke(&data)?.collect()?;
    assert_eq!(out.column("timestamp")?.null_count(), 1);
    Ok(())
}

#[test]
fn test_format_uses_full_month() {
    assert!(format_uses_full_month("%B"));
    assert!(format_uses_full_month("%Y-%B-%d"));
    assert!(format_uses_full_month("%%%B"));
    assert!(!format_uses_full_month("%%B"));
    assert!(!format_uses_full_month("%%%%B"));
    assert!(!format_uses_full_month("%b"));
    assert!(!format_uses_full_month("%h"));
    assert!(!format_uses_full_month("%m"));
    assert!(!format_uses_full_month("%Y-%m-%d%"));
}

#[test]
fn test_strptime_rejects_full_month_exact() -> Fallible<()> {
    let domain = LazyFrameDomain::new(vec![SeriesDomain::new(
        "date",
        AtomDomain::<String>::default(),
    )])?;
    let data = df!("date" => ["2020-Feb-01"])?.lazy();

    let cases = [
        (DataType::Date, "%Y-%B-%d"),
        (DataType::Date, "%Y-%%%B-%d"),
        (
            DataType::Datetime(TimeUnit::Microseconds, None),
            "%Y-%B-%d %H:%M:%S",
        ),
        (
            DataType::Datetime(TimeUnit::Milliseconds, None),
            "%Y-%B-%d %H:%M:%S",
        ),
    ];

    for (dtype, format) in cases {
        let expr = col("date").str().strptime(
            dtype.clone(),
            StrptimeOptions {
                format: Some(format.into()),
                strict: false,
                exact: true,
                cache: true,
            },
            lit("null"),
        );
        let err = make_stable_lazyframe(
            domain.clone(),
            FrameDistance(SymmetricDistance),
            data.clone().select([expr]),
        )
        .map(|_| ())
        .unwrap_err();
        assert_eq!(
            err.variant,
            ErrorVariant::MakeTransformation,
            "expected MakeTransformation for dtype {dtype:?} and format {format}"
        );
        assert!(
            err.message
                .as_deref()
                .is_some_and(|msg| msg.contains("exact=false")),
            "expected error message to suggest exact=false, got: {:?}",
            err.message
        );
    }
    Ok(())
}

#[test]
fn test_strptime_allows_full_month_non_exact_and_other_formats() -> Fallible<()> {
    let domain = LazyFrameDomain::new(vec![SeriesDomain::new(
        "value",
        AtomDomain::<String>::default(),
    )])?;

    let cases = [
        (DataType::Date, "%Y-%B-%d", false, "2020-Feb-01", 0),
        (
            DataType::Datetime(TimeUnit::Microseconds, None),
            "%Y-%B-%d %H:%M:%S",
            false,
            "2020-Feb-01 00:00:00",
            0,
        ),
        (
            DataType::Datetime(TimeUnit::Milliseconds, None),
            "%Y-%B-%d %H:%M:%S",
            false,
            "2020-Feb-01 00:00:00",
            0,
        ),
        (DataType::Date, "%Y-%m-%%B-%d", true, "2020-02-%B-01", 0),
        (DataType::Date, "%Y-%m-%%%%B-%d", true, "2020-02-%%B-01", 0),
        (DataType::Date, "%Y-%b-%d", true, "2020-Feb-01", 0),
        (DataType::Date, "%Y-%h-%d", true, "2020-Feb-01", 0),
        (DataType::Date, "%Y-%m-%d", true, "2020-02-01", 0),
        (DataType::Time, "%B %H:%M:%S", true, "January 01:02:03", 0),
    ];

    for (dtype, format, exact, input, expected_nulls) in cases {
        let data = df!("value" => [input])?.lazy();
        let expr = col("value").str().strptime(
            dtype.clone(),
            StrptimeOptions {
                format: Some(format.into()),
                strict: false,
                exact,
                cache: true,
            },
            lit("null"),
        );
        let t = make_stable_lazyframe(
            domain.clone(),
            FrameDistance(SymmetricDistance),
            data.clone().select([expr]),
        )?;
        let out = t.invoke(&data)?.collect()?;
        assert_eq!(
            out.column("value")?.null_count(),
            expected_nulls,
            "unexpected null count for dtype {dtype:?}, format {format}, exact={exact}"
        );
    }
    Ok(())
}
