use std::collections::{HashMap, HashSet};

use crate::bootstrap::arguments::BootType;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SupportingElementsKind {
    Measurement,
    Transformation,
    Odometer,
    Function,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum TypeExpr {
    Path {
        segments: Vec<String>,
        args: Vec<TypeExpr>,
    },
    Tuple(Vec<TypeExpr>),
    Other(String),
}

impl TypeExpr {
    pub fn to_plain_string(&self) -> String {
        match self {
            TypeExpr::Path { segments, args } => {
                let head = segments.join("::");
                if args.is_empty() {
                    head
                } else {
                    let rendered_args = args
                        .iter()
                        .map(TypeExpr::to_plain_string)
                        .collect::<Vec<_>>()
                        .join(", ");
                    format!("{head}<{rendered_args}>")
                }
            }
            TypeExpr::Tuple(elems) => {
                if elems.len() == 1 {
                    format!("({},)", elems[0].to_plain_string())
                } else {
                    let rendered = elems
                        .iter()
                        .map(TypeExpr::to_plain_string)
                        .collect::<Vec<_>>()
                        .join(", ");
                    format!("({rendered})")
                }
            }
            TypeExpr::Other(raw) => raw.clone(),
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SupportingElement {
    pub label: String,
    pub ty: TypeExpr,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ParsedSupportingElements {
    pub kind: SupportingElementsKind,
    pub elements: Vec<SupportingElement>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AssociatedOwner {
    Domain,
    Metric,
    Measure,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum GenericRole {
    Domain,
    Metric,
    Measure,
    DataType,
    Associated { owner: Option<AssociatedOwner> },
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SupportingElementParam {
    pub name: String,
    pub description: Option<String>,
    pub is_exposed: bool,
    pub role: GenericRole,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SupportingElements {
    pub kind: SupportingElementsKind,
    pub elements: Vec<SupportingElement>,
    pub params: Vec<SupportingElementParam>,
}

pub fn reconcile_supporting_elements(
    parsed: ParsedSupportingElements,
    fn_generics: &[String],
    bootstrap_generics: &HashMap<String, BootType>,
    doc_generics: &HashMap<String, String>,
) -> SupportingElements {
    let fn_generic_set: HashSet<&str> = fn_generics.iter().map(String::as_str).collect();
    let mut seen: HashSet<String> = HashSet::new();
    let mut collected: Vec<(String, bool)> = Vec::new();

    for element in &parsed.elements {
        collect_params(&element.ty, &fn_generic_set, &mut seen, &mut collected);
    }

    let params = collected
        .into_iter()
        .map(|(name, is_associated)| {
            let description = doc_generics.get(&name).cloned();
            let is_exposed = if is_associated {
                false
            } else {
                !bootstrap_generics.get(&name).is_some_and(|b| b.suppress)
            };
            let role = classify_generic_role(&name, is_associated, parsed.kind);
            SupportingElementParam {
                name,
                description,
                is_exposed,
                role,
            }
        })
        .collect();

    SupportingElements {
        kind: parsed.kind,
        elements: parsed.elements,
        params,
    }
}

fn collect_params(
    ty: &TypeExpr,
    fn_generic_set: &HashSet<&str>,
    seen: &mut HashSet<String>,
    out: &mut Vec<(String, bool)>,
) {
    match ty {
        TypeExpr::Path { segments, args } => {
            if segments.len() == 1 {
                let ident = &segments[0];
                if args.is_empty() && fn_generic_set.contains(ident.as_str()) {
                    if seen.insert(ident.clone()) {
                        out.push((ident.clone(), false));
                    }
                    return;
                }
            } else if segments.len() >= 2 && fn_generic_set.contains(segments[0].as_str()) {
                let base = &segments[0];
                if seen.insert(base.clone()) {
                    out.push((base.clone(), false));
                }
                let full = segments.join("::");
                if seen.insert(full.clone()) {
                    out.push((full, true));
                }
            }

            for arg in args {
                collect_params(arg, fn_generic_set, seen, out);
            }
        }
        TypeExpr::Tuple(elems) => {
            for elem in elems {
                collect_params(elem, fn_generic_set, seen, out);
            }
        }
        TypeExpr::Other(_) => {}
    }
}

fn classify_base_role(name: &str, kind: SupportingElementsKind) -> GenericRole {
    match name {
        "DI" | "DO" | "D" | "DIA" | "DOA" | "DK" | "DV" => GenericRole::Domain,
        "MI" | "M" => GenericRole::Metric,
        "MO" => match kind {
            SupportingElementsKind::Measurement | SupportingElementsKind::Odometer => {
                GenericRole::Measure
            }
            SupportingElementsKind::Transformation => GenericRole::Metric,
            SupportingElementsKind::Function => GenericRole::DataType,
        },
        _ => GenericRole::DataType,
    }
}

fn classify_generic_role(
    name: &str,
    is_associated: bool,
    kind: SupportingElementsKind,
) -> GenericRole {
    if !is_associated {
        return classify_base_role(name, kind);
    }

    let base = name.split("::").next().unwrap_or("");
    let owner = match classify_base_role(base, kind) {
        GenericRole::Domain => Some(AssociatedOwner::Domain),
        GenericRole::Metric => Some(AssociatedOwner::Metric),
        GenericRole::Measure => Some(AssociatedOwner::Measure),
        GenericRole::DataType | GenericRole::Associated { .. } => None,
    };
    GenericRole::Associated { owner }
}
