use std::collections::HashMap;

use pretty_assertions::assert_eq;
use syn::ReturnType;

use crate::{
    AssociatedOwner, Function, GenericRole, ParsedSupportingElements, SupportingElement,
    SupportingElementParam, SupportingElements, SupportingElementsKind, TypeExpr,
    supporting_elements::reconcile_supporting_elements,
};

use super::{arguments::BootType, docstring::BootstrapDocstring};

#[test]
fn test_docstring_description_from_attrs() {
    let name = "fake_name".to_string();
    let attrs = vec![];
    let output = ReturnType::Default;
    let path = None;
    let features = vec!["feature_1".to_string(), "feature_2".to_string()];

    let result = BootstrapDocstring::from_attrs(&name, attrs, &output, path, features);

    let docstring = result.expect("from_attrs failed");
    let description = docstring.description.unwrap();

    assert_eq!(
        description,
        "Required features: `feature_1`, `feature_2`".to_string()
    );
    assert_eq!(docstring.supporting_elements, None);
}

#[test]
fn test_measurement_supporting_elements_order() {
    let name = "make_noisy_top_k".to_string();
    let output: ReturnType = syn::parse_str(
        "-> Fallible<Measurement<VectorDomain<AtomDomain<TIA>>, LInfDistance<TIA>, MO, Vec<usize>>>",
    )
    .expect("valid return type");

    let docstring = BootstrapDocstring::from_attrs(&name, vec![], &output, None, vec![])
        .expect("from_attrs failed");

    assert!(
        !docstring
            .description
            .as_deref()
            .unwrap_or_default()
            .contains("Supporting Elements")
    );
    let parsed = docstring
        .supporting_elements
        .expect("expected supporting elements");

    assert_eq!(parsed.kind, SupportingElementsKind::Measurement);
    let labels_and_types: Vec<(&str, String)> = parsed
        .elements
        .iter()
        .map(|e| (e.label.as_str(), e.ty.to_plain_string()))
        .collect();
    assert_eq!(
        labels_and_types,
        vec![
            ("Input Domain:", "VectorDomain<AtomDomain<TIA>>".to_string()),
            ("Input Metric:", "LInfDistance<TIA>".to_string()),
            ("Output Measure:", "MO".to_string()),
            ("Output Type:", "Vec<usize>".to_string()),
        ]
    );
}

#[test]
fn test_transformation_supporting_elements_order() {
    let name = "make_sum".to_string();
    let output: ReturnType = syn::parse_str(
        "-> Fallible<Transformation<VectorDomain<AtomDomain<T>>, MI, AtomDomain<T>, AbsoluteDistance<T>>>",
    )
    .expect("valid return type");

    let docstring = BootstrapDocstring::from_attrs(&name, vec![], &output, None, vec![])
        .expect("from_attrs failed");
    let parsed = docstring
        .supporting_elements
        .expect("expected supporting elements");

    assert_eq!(parsed.kind, SupportingElementsKind::Transformation);
    let labels_and_types: Vec<(&str, String)> = parsed
        .elements
        .iter()
        .map(|e| (e.label.as_str(), e.ty.to_plain_string()))
        .collect();
    assert_eq!(
        labels_and_types,
        vec![
            ("Input Domain:", "VectorDomain<AtomDomain<T>>".to_string()),
            ("Input Metric:", "MI".to_string()),
            ("Output Domain:", "AtomDomain<T>".to_string()),
            ("Output Metric:", "AbsoluteDistance<T>".to_string()),
        ]
    );
}

#[test]
fn test_odometer_supporting_elements_order_and_colons() {
    let name = "make_fully_adaptive_composition".to_string();
    let output: ReturnType =
        syn::parse_str("-> Fallible<Odometer<DI, MI, MO, Measurement<DI, MI, MO, TO>, TO>>")
            .expect("valid return type");

    let docstring = BootstrapDocstring::from_attrs(&name, vec![], &output, None, vec![])
        .expect("from_attrs failed");
    let parsed = docstring
        .supporting_elements
        .expect("expected supporting elements");

    assert_eq!(parsed.kind, SupportingElementsKind::Odometer);
    let labels_and_types: Vec<(&str, String)> = parsed
        .elements
        .iter()
        .map(|e| (e.label.as_str(), e.ty.to_plain_string()))
        .collect();
    assert_eq!(
        labels_and_types,
        vec![
            ("Input Domain:", "DI".to_string()),
            ("Input Metric:", "MI".to_string()),
            ("Output Measure:", "MO".to_string()),
            ("Query:", "Measurement<DI, MI, MO, TO>".to_string()),
            ("Answer:", "TO".to_string()),
        ]
    );
    assert!(parsed.elements.iter().all(|e| e.label.ends_with(':')));
}

#[test]
fn test_function_supporting_elements_order() {
    let name = "make_consistent_b_ary_tree".to_string();
    let output: ReturnType =
        syn::parse_str("-> Fallible<Function<Vec<TIA>, Vec<TOA>>>").expect("valid return type");

    let docstring = BootstrapDocstring::from_attrs(&name, vec![], &output, None, vec![])
        .expect("from_attrs failed");
    let parsed = docstring
        .supporting_elements
        .expect("expected supporting elements");

    assert_eq!(parsed.kind, SupportingElementsKind::Function);
    let labels_and_types: Vec<(&str, String)> = parsed
        .elements
        .iter()
        .map(|e| (e.label.as_str(), e.ty.to_plain_string()))
        .collect();
    assert_eq!(
        labels_and_types,
        vec![
            ("Input Type:", "Vec<TIA>".to_string()),
            ("Output Type:", "Vec<TOA>".to_string()),
        ]
    );
}

#[test]
fn test_reconcile_preserves_suppressed_generics_and_classifies_roles() {
    let output: ReturnType =
        syn::parse_str("-> Fallible<Measurement<DI, MI, MO, DI::Carrier>>").unwrap();
    let parsed =
        BootstrapDocstring::from_attrs(&"make_laplace".to_string(), vec![], &output, None, vec![])
            .unwrap()
            .supporting_elements
            .unwrap();

    let fn_generics = vec!["DI".to_string(), "MI".to_string(), "MO".to_string()];
    let mut bootstrap_generics = HashMap::new();
    bootstrap_generics.insert(
        "DI".to_string(),
        BootType {
            suppress: true,
            ..Default::default()
        },
    );
    bootstrap_generics.insert(
        "MI".to_string(),
        BootType {
            suppress: true,
            ..Default::default()
        },
    );
    bootstrap_generics.insert(
        "MO".to_string(),
        BootType {
            suppress: false,
            ..Default::default()
        },
    );

    let mut doc_generics = HashMap::new();
    doc_generics.insert(
        "DI".to_string(),
        "Domain of the data to be released.".to_string(),
    );
    doc_generics.insert("MI".to_string(), "Input Metric.".to_string());
    doc_generics.insert("MO".to_string(), "Output Measure.".to_string());

    let reconciled =
        reconcile_supporting_elements(parsed, &fn_generics, &bootstrap_generics, &doc_generics);

    assert_eq!(
        reconciled.params,
        vec![
            SupportingElementParam {
                name: "DI".to_string(),
                description: Some("Domain of the data to be released.".to_string()),
                is_exposed: false,
                role: GenericRole::Domain,
            },
            SupportingElementParam {
                name: "MI".to_string(),
                description: Some("Input Metric.".to_string()),
                is_exposed: false,
                role: GenericRole::Metric,
            },
            SupportingElementParam {
                name: "MO".to_string(),
                description: Some("Output Measure.".to_string()),
                is_exposed: true,
                role: GenericRole::Measure,
            },
            SupportingElementParam {
                name: "DI::Carrier".to_string(),
                description: None,
                is_exposed: false,
                role: GenericRole::Associated {
                    owner: Some(AssociatedOwner::Domain),
                },
            },
        ]
    );
}

#[test]
fn test_reconcile_associated_collects_base_generic_first() {
    let output: ReturnType = syn::parse_str(
        "-> Fallible<Transformation<VectorDomain<AtomDomain<S::Item>>, SymmetricDistance, AtomDomain<S::Item>, AbsoluteDistance<S::Item>>>",
    )
    .unwrap();
    let parsed =
        BootstrapDocstring::from_attrs(&"make_variance".to_string(), vec![], &output, None, vec![])
            .unwrap()
            .supporting_elements
            .unwrap();

    let fn_generics = vec!["S".to_string()];
    let bootstrap_generics = HashMap::new();
    let mut doc_generics = HashMap::new();
    doc_generics.insert(
        "S".to_string(),
        "Summation algorithm to use on data type `T`.".to_string(),
    );

    let reconciled: SupportingElements =
        reconcile_supporting_elements(parsed, &fn_generics, &bootstrap_generics, &doc_generics);

    assert_eq!(
        reconciled.params,
        vec![
            SupportingElementParam {
                name: "S".to_string(),
                description: Some("Summation algorithm to use on data type `T`.".to_string()),
                is_exposed: true,
                role: GenericRole::DataType,
            },
            SupportingElementParam {
                name: "S::Item".to_string(),
                description: None,
                is_exposed: false,
                role: GenericRole::Associated { owner: None },
            },
        ]
    );
}

#[test]
fn test_reconcile_transformation_mo_is_metric() {
    let parsed = ParsedSupportingElements {
        kind: SupportingElementsKind::Transformation,
        elements: vec![
            SupportingElement {
                label: "Input Domain:".to_string(),
                ty: TypeExpr::Path {
                    segments: vec!["D".to_string()],
                    args: vec![],
                },
            },
            SupportingElement {
                label: "Input Metric:".to_string(),
                ty: TypeExpr::Path {
                    segments: vec!["MI".to_string()],
                    args: vec![],
                },
            },
            SupportingElement {
                label: "Output Domain:".to_string(),
                ty: TypeExpr::Path {
                    segments: vec!["D".to_string()],
                    args: vec![],
                },
            },
            SupportingElement {
                label: "Output Metric:".to_string(),
                ty: TypeExpr::Path {
                    segments: vec!["MO".to_string()],
                    args: vec![],
                },
            },
        ],
    };

    let reconciled = reconcile_supporting_elements(
        parsed,
        &["D".to_string(), "MI".to_string(), "MO".to_string()],
        &HashMap::new(),
        &HashMap::new(),
    );
    let mo = reconciled
        .params
        .iter()
        .find(|p| p.name == "MO")
        .expect("MO param");
    assert_eq!(mo.role, GenericRole::Metric);
}

#[test]
fn test_supporting_elements_error_matrix() {
    let cases = [
        (
            "-> Measurement<DI, MI, MO>",
            "Measurement needs 4 angle-bracketed arguments",
        ),
        (
            "-> Transformation<DI, MI>",
            "Transformation needs 4 angle-bracketed arguments",
        ),
        (
            "-> Odometer<DI, MI, MO, Q>",
            "Odometer needs 5 angle-bracketed arguments",
        ),
        (
            "-> Function<TI>",
            "Function needs 2 angle-bracketed arguments",
        ),
        (
            "-> Fallible<Measurement<DI, MI, MO, TO>, Extra>",
            "Fallible needs 1 angle-bracketed argument",
        ),
        (
            "-> Measurement",
            "Measurement needs angle-bracketed arguments",
        ),
        (
            "-> Transformation",
            "Transformation needs angle-bracketed arguments",
        ),
        ("-> Odometer", "Odometer needs angle-bracketed arguments"),
        ("-> Function", "Function needs angle-bracketed arguments"),
        ("-> Fallible", "Fallible needs an angle-bracketed argument"),
        ("-> Fallible<'a>", "argument to Fallible must be a type"),
    ];

    for (sig, expected_err) in cases {
        let output: ReturnType = syn::parse_str(sig).expect("syn should parse return type");
        let err =
            BootstrapDocstring::from_attrs(&"bad_fn".to_string(), vec![], &output, None, vec![])
                .expect_err(&format!("expected error for `{sig}`"));
        let msg = err.to_string();
        assert!(
            msg.contains(expected_err),
            "for `{sig}`, expected `{expected_err}`, got `{msg}`"
        );
        if !sig.contains("Fallible") {
            assert!(
                !msg.contains("Fallible"),
                "for `{sig}`, error should not mention Fallible: `{msg}`"
            );
        }
    }
}

#[test]
fn test_reconcile_function_preserves_supporting_elements_and_exposed_generic_args() {
    let attr_args = vec![syn::parse_str::<syn::Meta>("generics(DI(suppress))").unwrap()];
    let item_fn: syn::ItemFn = syn::parse_str(
        r#"
        /// Make a demo measurement.
        ///
        /// # Arguments
        /// * `scale` - Noise scale parameter.
        ///
        /// # Generics
        /// * `DI` - Input Domain description.
        /// * `MO` - Output Measure description.
        pub fn make_demo<DI, MO>(scale: f64) -> Fallible<Measurement<DI, AbsoluteDistance<f64>, MO, f64>> {
            unimplemented!()
        }
        "#,
    )
    .expect("valid function item");

    let func = Function::from_ast(attr_args, item_fn, Some("measurements"))
        .expect("Function::from_ast failed");

    let type_args: Vec<(&str, Option<&str>)> = func
        .args
        .iter()
        .filter(|arg| arg.is_type)
        .map(|arg| (arg.name.as_deref().unwrap(), arg.description.as_deref()))
        .collect();
    assert_eq!(type_args, vec![("MO", Some("Output Measure description."))]);

    let arg_names: Vec<&str> = func
        .args
        .iter()
        .map(|arg| arg.name.as_deref().unwrap())
        .collect();
    assert_eq!(arg_names, vec!["scale", "MO"]);

    let se = func
        .supporting_elements
        .expect("expected supporting_elements");
    assert_eq!(
        se.params,
        vec![
            SupportingElementParam {
                name: "DI".to_string(),
                description: Some("Input Domain description.".to_string()),
                is_exposed: false,
                role: GenericRole::Domain,
            },
            SupportingElementParam {
                name: "MO".to_string(),
                description: Some("Output Measure description.".to_string()),
                is_exposed: true,
                role: GenericRole::Measure,
            },
        ]
    );
}
