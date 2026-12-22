use crate::codegen::supporting_elements::{
    markdown_inline_to_rst, render_python_supporting_elements, render_r_supporting_elements,
};
use crate::codegen::{python, r};
use crate::{
    Argument, AssociatedOwner, Deprecation, Function, GenericRole, SupportingElement,
    SupportingElementParam, SupportingElements, SupportingElementsKind, TypeExpr, TypeRecipe,
    Value,
};
use pretty_assertions::assert_eq;
use std::collections::HashMap;

fn make_argument() -> Argument {
    Argument {
        name: Some("fake_argument".to_string()),
        c_type: Some("double".to_string()),
        rust_type: Some(TypeRecipe::Name("f64".to_string())),
        hint: None,
        description: Some("fake description".to_string()),
        default: Some(Value::Float(99.9)),
        is_type: false,
        do_not_convert: false,
        example: None,
    }
}

fn make_function(parameter_argument: Argument, return_argument: Argument) -> Function {
    Function {
        name: "fake_function".to_string(),
        // In practice, the description string will already include info about features.
        // This is tested separately.
        description: Some("fake description".to_string()),
        supporting_elements: None,
        features: vec!["fake_feature".to_string()],
        args: vec![parameter_argument],
        derived_types: vec![],
        ret: return_argument,
        supports_partial: false,
        has_ffi: true,
        deprecation: Some(Deprecation {
            since: "1.2.3.4".to_string(),
            note: "fake note".to_string(),
        }),
    }
}

#[test]
fn test_python_code_generation() {
    let parameter_argument = make_argument();
    let return_argument = make_argument();
    let function = make_function(parameter_argument, return_argument);

    let typemap: HashMap<String, String> =
        serde_json::from_str(&include_str!("python_typemap.json")).unwrap();
    let actual_code =
        python::generate_function("fake_module", &function, &typemap, &HashMap::new());
    let expected_code = "
@deprecated(version=\"1.2.3.4\", reason=\"fake note\")
def fake_function(
    fake_argument = 99.9
):
    r\"\"\"fake description

    .. end-markdown

    :param fake_argument: fake description
    :return: fake description
    :raises TypeError: if an argument's type differs from the expected type
    :raises UnknownTypeException: if a type argument fails to parse
    \"\"\"
    assert_features(\"fake_feature\")

    # No type arguments to standardize.
    # Convert arguments to c types.
    c_fake_argument = py_to_c(fake_argument, c_type=ctypes.c_double, type_name=\"f64\")

    # Call library function.
    lib_function = lib.opendp_fake_module__fake_function
    lib_function.argtypes = [ctypes.c_double]
    lib_function.restype = ctypes.c_double

    output = c_to_py(lib_function(c_fake_argument))
    return output
";
    assert_eq!(actual_code, expected_code);
}

#[test]
fn test_python_serialization_return_types() {
    let typemap: HashMap<String, String> =
        serde_json::from_str(&include_str!("python_typemap.json")).unwrap();
    for return_type in [
        "AnyMeasurement *",
        "AnyTransformation *",
        "AnyDomain *",
        "AnyMetric *",
        "AnyMeasure *",
        "AnyFunction *",
        "AnyOdometer *",
    ] {
        let mut function = make_function(make_argument(), make_argument());
        function.ret.c_type = Some(format!("FfiResult<{return_type}>"));
        let code = python::generate_function("fake_module", &function, &typemap, &HashMap::new());
        assert!(code.contains("output.__opendp_dict__"), "{return_type}");
    }
    for return_type in ["AnyObject *", "AnyQueryable *", "int", "char *"] {
        let mut function = make_function(make_argument(), make_argument());
        function.ret.c_type = Some(format!("FfiResult<{return_type}>"));
        let code = python::generate_function("fake_module", &function, &typemap, &HashMap::new());
        assert!(!code.contains("output.__opendp_dict__"), "{return_type}");
    }
}

#[test]
fn test_r_code_generation() {
    let parameter_argument = make_argument();
    let return_argument = make_argument();
    let function = make_function(parameter_argument, return_argument);

    let hierarchy: HashMap<String, Vec<String>> =
        serde_json::from_str(&include_str!("type_hierarchy.json")).unwrap();
    let actual_code = r::r::generate_r_function("fake_module", &function, &hierarchy);
    let expected_code = "
#' fake description
#'
#' @concept fake_module
#' @param fake_argument fake description
#' @return fake description
#' @export
fake_function <- function(
  fake_argument = 99.9
) {
  .Deprecated(msg = \"fake note\")
  assert_features(\"fake_feature\")

  # No type arguments to standardize.
  log_ <- new_constructor_log(\"fake_function\", \"fake_module\", new_hashtab(
    list(\"fake_argument\"),
    list(unbox2(fake_argument))
  ))

  # Assert that arguments are correctly typed.
  rt_assert_is_similar(expected = \"f64\", inferred = rt_infer(fake_argument))

  # Call wrapper function.
  output <- .Call(
    \"fake_module__fake_function\",
    fake_argument,
    log_, PACKAGE = \"opendp\")
  output
}
";
    assert_eq!(actual_code, expected_code);
}

#[test]
fn test_r_core_vector_transformations_remain_supported() {
    let hierarchy: HashMap<String, Vec<String>> =
        serde_json::from_str(&include_str!("type_hierarchy.json")).unwrap();
    let python_typemap: HashMap<String, String> =
        serde_json::from_str(&include_str!("python_typemap.json")).unwrap();

    for name in [
        "make_clamp",
        "make_impute_constant",
        "make_count",
        "make_sum",
        "make_mean",
        "make_variance",
    ] {
        let mut function = make_function(make_argument(), make_argument());
        function.name = name.to_string();

        let r_code = r::r::generate_r_function("transformations", &function, &hierarchy);
        assert!(
            !r_code.contains(".Deprecated("),
            "{name} should remain supported in R"
        );

        let python_code = python::generate_function(
            "transformations",
            &function,
            &python_typemap,
            &HashMap::new(),
        );
        assert!(
            python_code.contains("@deprecated("),
            "{name} should remain deprecated in Python"
        );
    }

    for (module, name) in [
        ("transformations", "make_resize"),
        ("transformations", "make_count_by"),
        ("measurements", "make_sum"),
    ] {
        let mut function = make_function(make_argument(), make_argument());
        function.name = name.to_string();

        let r_code = r::r::generate_r_function(module, &function, &hierarchy);
        assert!(
            r_code.contains(".Deprecated("),
            "{module}::{name} should remain deprecated"
        );
    }
}

fn path_expr(name: &str, args: Vec<TypeExpr>) -> TypeExpr {
    TypeExpr::Path {
        segments: name.split("::").map(str::to_string).collect(),
        args,
    }
}

fn noisy_top_k_supporting_elements() -> SupportingElements {
    SupportingElements {
        kind: SupportingElementsKind::Measurement,
        elements: vec![
            SupportingElement {
                label: "Input Domain:".to_string(),
                ty: path_expr(
                    "VectorDomain",
                    vec![path_expr("AtomDomain", vec![path_expr("TIA", vec![])])],
                ),
            },
            SupportingElement {
                label: "Input Metric:".to_string(),
                ty: path_expr("LInfDistance", vec![path_expr("TIA", vec![])]),
            },
            SupportingElement {
                label: "Output Measure:".to_string(),
                ty: path_expr("MO", vec![]),
            },
            SupportingElement {
                label: "Output Type:".to_string(),
                ty: path_expr("Vec", vec![path_expr("usize", vec![])]),
            },
        ],
        params: vec![
            SupportingElementParam {
                name: "TIA".to_string(),
                description: Some(
                    "Atom Input Type. Type of each element in the score vector.".to_string(),
                ),
                is_exposed: false,
                role: GenericRole::DataType,
            },
            SupportingElementParam {
                name: "MO".to_string(),
                description: Some("Output Measure.".to_string()),
                is_exposed: false,
                role: GenericRole::Measure,
            },
        ],
    }
}

#[test]
fn test_python_supporting_elements_noisy_top_k() {
    let mut function = make_function(make_argument(), make_argument());
    function.name = "make_noisy_top_k".to_string();
    function.deprecation = None;
    function.supporting_elements = Some(noisy_top_k_supporting_elements());

    let typemap: HashMap<String, String> =
        serde_json::from_str(&include_str!("python_typemap.json")).unwrap();
    let code = python::generate_function("measurements", &function, &typemap, &HashMap::new());

    let expected_block = "\
    .. end-markdown

    **Supporting Elements:**

    * Input Domain:   :py:func:`VectorDomain <opendp.domains.vector_domain>`\\ <:py:func:`AtomDomain <opendp.domains.atom_domain>`\\ <``TIA``>>
    * Input Metric:   :py:func:`LInfDistance <opendp.metrics.linf_distance>`\\ <``TIA``>
    * Output Measure: ``MO``
    * Output Type:    ``Vec<usize>``

    Where (see :ref:`Typing <typing-user-guide>`):

    * ``TIA``: Atom Input Type. Type of each element in the score vector.
    * ``MO`` (:py:class:`~opendp.mod.Measure`): Output Measure.

    :param fake_argument: fake description";

    assert!(
        code.contains(expected_block),
        "generated code did not contain expected RST block:\n{code}"
    );
}

#[test]
fn test_python_supporting_elements_laplace_suppressed_and_exposed() {
    let se = SupportingElements {
        kind: SupportingElementsKind::Measurement,
        elements: vec![
            SupportingElement {
                label: "Input Domain:".to_string(),
                ty: path_expr("DI", vec![]),
            },
            SupportingElement {
                label: "Input Metric:".to_string(),
                ty: path_expr("MI", vec![]),
            },
            SupportingElement {
                label: "Output Measure:".to_string(),
                ty: path_expr("MO", vec![]),
            },
            SupportingElement {
                label: "Output Type:".to_string(),
                ty: path_expr("DI::Carrier", vec![]),
            },
        ],
        params: vec![
            SupportingElementParam {
                name: "DI".to_string(),
                description: Some(
                    "Domain of the data type to be released. Valid values are `VectorDomain<AtomDomain<T>>` or `AtomDomain<T>`"
                        .to_string(),
                ),
                is_exposed: false,
                role: GenericRole::Domain,
            },
            SupportingElementParam {
                name: "MI".to_string(),
                description: Some(
                    "Metric used to measure distance between members of the input domain."
                        .to_string(),
                ),
                is_exposed: false,
                role: GenericRole::Metric,
            },
            SupportingElementParam {
                name: "MO".to_string(),
                description: Some(
                    "Measure used to quantify privacy loss. Valid values are just `MaxDivergence`"
                        .to_string(),
                ),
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
        ],
    };

    let rendered = render_python_supporting_elements(&se);
    let expected = "\
**Supporting Elements:**

* Input Domain:   ``DI``
* Input Metric:   ``MI``
* Output Measure: ``MO``
* Output Type:    ``DI::Carrier``

Where (see :ref:`Typing <typing-user-guide>`):

* ``DI`` (:py:class:`~opendp.mod.Domain`): Domain of the data type to be released. Valid values are :py:func:`VectorDomain <opendp.domains.vector_domain>`\\ <:py:func:`AtomDomain <opendp.domains.atom_domain>`\\ <``T``>> or :py:func:`AtomDomain <opendp.domains.atom_domain>`\\ <``T``>
* ``MI`` (:py:class:`~opendp.mod.Metric`): Metric used to measure distance between members of the input domain.
* ``MO`` (:py:class:`~opendp.mod.Measure`, parameter): Measure used to quantify privacy loss. Valid values are just :py:func:`MaxDivergence <opendp.measures.max_divergence>`
* ``DI::Carrier``: Carrier type of ``DI`` (see :py:attr:`Domain.carrier_type <opendp.mod.Domain.carrier_type>`).";

    assert_eq!(rendered, expected);
}

#[test]
fn test_python_supporting_elements_without_generics_omits_where_and_avoids_double_blank() {
    let se = SupportingElements {
        kind: SupportingElementsKind::Measurement,
        elements: vec![
            SupportingElement {
                label: "Input Domain:".to_string(),
                ty: path_expr("AtomDomain", vec![path_expr("f64", vec![])]),
            },
            SupportingElement {
                label: "Input Metric:".to_string(),
                ty: path_expr("AbsoluteDistance", vec![path_expr("f64", vec![])]),
            },
            SupportingElement {
                label: "Output Measure:".to_string(),
                ty: path_expr("Approximate", vec![path_expr("MaxDivergence", vec![])]),
            },
            SupportingElement {
                label: "Output Type:".to_string(),
                ty: path_expr("f64", vec![]),
            },
        ],
        params: vec![],
    };

    let rendered = render_python_supporting_elements(&se);
    assert!(!rendered.contains("Where"));
    assert!(rendered.contains(
        ":py:func:`Approximate <opendp.measures.approximate>`\\ <:py:func:`MaxDivergence <opendp.measures.max_divergence>`>"
    ));

    let mut function = make_function(make_argument(), make_argument());
    function.args.clear();
    function.ret.description = None;
    function.deprecation = None;
    function.supporting_elements = Some(se);

    let typemap: HashMap<String, String> =
        serde_json::from_str(&include_str!("python_typemap.json")).unwrap();
    let code = python::generate_function("measurements", &function, &typemap, &HashMap::new());
    assert!(
        code.contains("* Output Type:    ``f64``\n\n    :raises TypeError:"),
        "expected single blank line before :raises when doc_args and ret_arg are empty:\n{code}"
    );
}

#[test]
fn test_python_supporting_elements_tuple_and_fallbacks_and_transformation_mo() {
    let se = SupportingElements {
        kind: SupportingElementsKind::Transformation,
        elements: vec![
            SupportingElement {
                label: "Input Domain:".to_string(),
                ty: path_expr("AnyDomain", vec![]),
            },
            SupportingElement {
                label: "Input Metric:".to_string(),
                ty: path_expr("CustomMetric", vec![path_expr("T", vec![])]),
            },
            SupportingElement {
                label: "Output Domain:".to_string(),
                ty: path_expr("ExprDomain", vec![]),
            },
            SupportingElement {
                label: "Output Metric:".to_string(),
                ty: path_expr(
                    "Option",
                    vec![TypeExpr::Tuple(vec![
                        path_expr("f64", vec![]),
                        path_expr("MO", vec![]),
                    ])],
                ),
            },
        ],
        params: vec![
            SupportingElementParam {
                name: "T".to_string(),
                description: None,
                is_exposed: true,
                role: GenericRole::DataType,
            },
            SupportingElementParam {
                name: "MO".to_string(),
                description: None,
                is_exposed: true,
                role: GenericRole::Metric,
            },
        ],
    };

    let rendered = render_python_supporting_elements(&se);
    assert!(rendered.contains("* Input Domain:  :py:class:`~opendp.mod.Domain`"));
    assert!(rendered.contains("* Input Metric:  ``CustomMetric<T>``"));
    assert!(rendered.contains("* Output Domain: ``ExprDomain``"));
    assert!(rendered.contains("* Output Metric: ``Option<(f64, MO)>``"));
    assert!(rendered.contains("* ``T`` (parameter): Data Type."));
    assert!(
        rendered.contains("* ``MO`` (:py:class:`~opendp.mod.Metric`, parameter): Output Metric.")
    );
    assert!(!rendered.contains("Measure"));
}

#[test]
fn test_markdown_inline_to_rst_edge_cases() {
    assert_eq!(
        markdown_inline_to_rst("One of `MaxDivergence`\nor `ZeroConcentratedDivergence`."),
        "One of :py:func:`MaxDivergence <opendp.measures.max_divergence>` or :py:func:`ZeroConcentratedDivergence <opendp.measures.zero_concentrated_divergence>`."
    );
    assert_eq!(markdown_inline_to_rst("foo`bar`baz"), "foo\\ ``bar``\\ baz");
    assert_eq!(
        markdown_inline_to_rst("(`MaxDivergence`) and ``already_lit``"),
        "(:py:func:`MaxDivergence <opendp.measures.max_divergence>`) and ``already_lit``"
    );
    assert_eq!(
        markdown_inline_to_rst("unclosed `tick stays"),
        "unclosed `tick stays"
    );
    assert_eq!(
        markdown_inline_to_rst("`ExtrinsicDomain`"),
        ":py:func:`ExtrinsicDomain <opendp.domains.user_domain>`"
    );
}

#[test]
fn test_markdown_inline_to_rst_empty_double_backticks() {
    let rendered = markdown_inline_to_rst("foo ```` bar");
    assert_eq!(rendered, "foo  bar");
    assert!(!rendered.contains("````"));

    let tight = markdown_inline_to_rst("foo````bar");
    assert_eq!(tight, "foobar");
    assert!(!tight.contains("````"));

    let followed = markdown_inline_to_rst("foo ```` ``already_lit`` bar");
    assert_eq!(followed, "foo  ``already_lit`` bar");
    assert!(!followed.contains("````"));
}

#[test]
fn test_r_supporting_elements_clean_markdown_and_none_description() {
    let se = noisy_top_k_supporting_elements();
    let rendered = render_r_supporting_elements(&se);
    assert_eq!(
        rendered,
        "\
**Supporting Elements:**

* Input Domain:   `VectorDomain<AtomDomain<TIA>>`
* Input Metric:   `LInfDistance<TIA>`
* Output Measure: `MO`
* Output Type:    `Vec<usize>`

Where:

* `TIA`: Atom Input Type. Type of each element in the score vector.
* `MO` (Measure): Output Measure."
    );
    assert!(!rendered.contains(":py:"));
    assert!(!rendered.contains(":ref:"));
    assert!(!rendered.contains("``"));
    assert!(!rendered.contains("\\ <"));

    let mut function = make_function(make_argument(), make_argument());
    function.name = "make_noisy_top_k".to_string();
    function.description = None;
    function.deprecation = None;
    function.supporting_elements = Some(se);

    let hierarchy: HashMap<String, Vec<String>> =
        serde_json::from_str(&include_str!("type_hierarchy.json")).unwrap();
    let r_code = r::r::generate_r_function("measurements", &function, &hierarchy);
    assert!(r_code.contains("#' **Supporting Elements:**"));
    assert!(r_code.contains("#' * Input Metric:   `LInfDistance<TIA>`"));
    assert!(r_code.contains("#' * Output Type:    `Vec<usize>`"));
    assert!(r_code.contains("#' Where:"));
    assert!(!r_code.contains(":py:"));
    assert!(!r_code.contains(":ref:"));
}
