normalize_features <- function(features) {
  normalized <- vapply(
    features,
    function(feature) {
      if (identical(feature, "floating-point")) {
        warning("\"floating-point\" is deprecated. Use \"idealized-numerics\" instead.", call. = FALSE)
        return("idealized-numerics")
      }
      feature
    },
    FUN.VALUE = character(1),
    USE.NAMES = FALSE
  )

  as.list(normalized)
}

assert_features <- function(...) {
  for (feature in normalize_features(list(...))) {
    if (!feature %in% getOption("opendp_features")) {
      stop("Attempted to use function that requires ", feature, " but ", feature, " is not enabled. See https://docs.opendp.org/en/stable/api/user-guide/#feature-listing, then call enable_features(\"", feature, "\")", call. = FALSE)
    }
  }
}

#' Enable features for the opendp package.
#'
#' See https://docs.opendp.org/en/stable/api/user-guide/#feature-listing for available features.
#'
#' @concept mod
#' @param ... features to enable
#' @export
enable_features <- function(...) {
  options(opendp_features = union(getOption("opendp_features"), normalize_features(list(...))))
}

#' Disable features in the opendp package.
#'
#' @concept mod
#' @param ... features to disable
#' @export
disable_features <- function(...) {
  features <- getOption("opendp_features")
  options(opendp_features = features[!features %in% normalize_features(list(...))])
}

is_space <- function(x) {
  inherits(x, "list") && length(x) == 2 && inherits(x[[1]], "domain") && inherits(x[[2]], "metric")
}

output_domain <- function(x) {
  if (inherits(x, "transformation")) {
    return(x("output_domain"))
  }

  if (is_space(x)) {
    return(x[[1]])
  }

  stop("expected a transformation or metric space. Got ", class(x), call. = FALSE)
}

output_metric <- function(x) {
  if (inherits(x, "transformation")) {
    return(x("output_metric"))
  }

  if (is_space(x)) {
    return(x[[2]])
  }

  stop("expected a transformation or metric space", call. = FALSE)
}

make_chain_dyn <- function(rhs, lhs, log) {
  if (is_space(lhs)) {
    return(rhs)
  }
  if (inherits(rhs, "transformation")) {
    if (inherits(lhs, "transformation")) {
      return(new_transformation(make_chain_tt(rhs, lhs)("ptr"), log))
    }
    rhs <- rhs("function")
  }
  if (inherits(rhs, "measurement")) {
    return(new_measurement(make_chain_mt(rhs, lhs)("ptr"), log))
  }
  if (inherits(rhs, "opendp_function")) {
    return(new_measurement(make_chain_pm(rhs, lhs)("ptr"), log))
  }
  stop("cannot chain lhs and rhs: ", class(lhs), ", ", class(rhs), call. = FALSE)
}

#' new transformation
#'
#' @concept mod
#' @param ptr pointer to the transformation struct
#' @param log call history
new_transformation <- function(ptr, log) {
  transformation <- function(attr, arg, d_in, d_out) {
    if (missing(attr) + missing(arg) + missing(d_in) != 2) {
      stop("expected exactly one of attr, arg or d_in", call. = FALSE)
    }
    if (missing(d_in)) {
      if (!missing(d_out)) {
        stop("expected d_in when d_out is specified", call. = FALSE)
      }
    } else if (missing(d_out)) {
      return(transformation_map(ptr, d_in))
    } else {
      return(transformation_check(ptr, d_in, d_out))
    }
    if (!missing(arg)) {
      return(transformation_invoke(ptr, arg))
    }

    switch(attr,
      input_domain = transformation_input_domain(ptr),
      input_metric = transformation_input_metric(ptr),
      output_domain = transformation_output_domain(ptr),
      output_metric = transformation_output_metric(ptr),
      `function` = transformation_function(ptr),
      json = jsonlite::toJSON(to_ast(log), pretty = TRUE),
      ptr = ptr,
      log = log,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(transformation) <- "transformation"
  transformation
}

#' @concept mod
#' @export
toString.transformation <- function(x, ...) {
  paste0(
    "Transformation(\n",
    "  input_domain=", toString(x("input_domain")), ",\n",
    "  input_metric=", toString(x("input_metric")), ",\n",
    "  output_domain=", toString(x("output_domain")), ",\n",
    "  output_metric=", toString(x("output_metric")), "\n",
    ")"
  )
}

#' @concept mod
#' @export
print.transformation <- function(x, ...) {
  cat(toString(x, ...))
}

#' new measurement
#'
#' @concept mod
#' @param ptr pointer to the measurement struct
#' @param log call history
new_measurement <- function(ptr, log) {
  measurement <- function(attr, arg, d_in, d_out) {
    if (missing(attr) + missing(arg) + missing(d_in) != 2) {
      stop("expected exactly one of attr, arg or d_in", call. = FALSE)
    }
    if (missing(d_in)) {
      if (!missing(d_out)) {
        stop("expected d_in when d_out is specified", call. = FALSE)
      }
    } else if (missing(d_out)) {
      return(measurement_map(ptr, d_in))
    } else {
      return(measurement_check(ptr, d_in, d_out))
    }
    if (!missing(arg)) {
      return(measurement_invoke(ptr, arg))
    }
    if (is.numeric(attr)) {
      stop("numeric attr not allowed; Did you mean 'arg='?", call. = FALSE)
    }
    switch(attr,
      input_domain = measurement_input_domain(ptr),
      input_metric = measurement_input_metric(ptr),
      output_measure = measurement_output_measure(ptr),
      `function` = measurement_function(ptr),
      json = jsonlite::toJSON(to_ast(log), pretty = TRUE),
      ptr = ptr,
      log = log,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(measurement) <- "measurement"
  measurement
}


#' @concept mod
#' @export
toString.measurement <- function(x, ...) {
  paste0(
    "Measurement(\n",
    "  input_domain=", toString(x("input_domain")), ",\n",
    "  input_metric=", toString(x("input_metric")), ",\n",
    "  output_measure=", toString(x("output_measure")), "\n",
    ")"
  )
}

#' @concept mod
#' @export
print.measurement <- function(x, ...) {
  cat(toString(x, ...))
}

#' new odometer
#'
#' @concept mod
#' @param ptr pointer to the odometer struct
#' @param log call history
new_odometer <- function(ptr, log) {
  odometer <- function(attr, arg) {
    if (missing(attr) + missing(arg) != 1) {
      stop("expected exactly one of attr or arg", call. = FALSE)
    }
    if (!missing(arg)) {
      return(odometer_invoke(ptr, arg))
    }
    if (is.numeric(attr)) {
      stop("numeric attr not allowed; Did you mean 'arg='?", call. = FALSE)
    }
    switch(attr,
      input_domain = odometer_input_domain(ptr),
      input_metric = odometer_input_metric(ptr),
      output_measure = odometer_output_measure(ptr),
      json = jsonlite::toJSON(to_ast(log), pretty = TRUE),
      ptr = ptr,
      log = log,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(odometer) <- "odometer"
  odometer
}

#' @concept mod
#' @export
toString.odometer <- function(x, ...) {
  paste0(
    "Odometer(\n",
    "  input_domain=", toString(x("input_domain")), ",\n",
    "  input_metric=", toString(x("input_metric")), ",\n",
    "  output_measure=", toString(x("output_measure")), "\n",
    ")"
  )
}

#' @concept mod
#' @export
print.odometer <- function(x, ...) {
  cat(toString(x, ...))
}

#' new domain
#'
#' @section Why honest-but-curious?:
#' The returned `descriptor` attribute must not be mutated.
#'
#' @concept mod
#' @param ptr a pointer to a domain
#' @param log call history
new_domain <- function(ptr, log) {
  domain <- function(attr, member) {
    if (missing(attr) + missing(member) != 1) {
      stop("expected exactly one of attr or member", call. = FALSE)
    }

    if (!missing(member)) {
      return(`_member`(ptr, member))
    }

    switch(attr,
      debug = domain_debug(ptr),
      type = domain_type(ptr),
      carrier_type = domain_carrier_type(ptr),
      descriptor = {
        assert_features("honest-but-curious")
        `_extrinsic_domain_descriptor`(ptr)
      },
      json = jsonlite::toJSON(to_ast(log), pretty = TRUE),
      ptr = ptr,
      log = log,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(domain) <- "domain"
  domain
}

#' @concept mod
#' @export
toString.domain <- function(x, ...) {
  x("debug")
}

#' @concept mod
#' @export
print.domain <- function(x, ...) {
  cat(toString(x, ...))
}

#' new metric
#'
#' @section Why honest-but-curious?:
#' The returned `descriptor` attribute must not be mutated.
#'
#' @concept mod
#' @param ptr a pointer to a metric
#' @param log call history
new_metric <- function(ptr, log) {
  metric <- function(attr) {
    switch(attr,
      debug = metric_debug(ptr),
      type = metric_type(ptr),
      distance_type = metric_distance_type(ptr),
      descriptor = {
        assert_features("honest-but-curious")
        `_extrinsic_metric_descriptor`(ptr)
      },
      json = jsonlite::toJSON(to_ast(log), pretty = TRUE),
      ptr = ptr,
      log = log,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(metric) <- "metric"
  metric
}

#' @concept mod
#' @export
toString.metric <- function(x, ...) {
  x("debug")
}

#' @concept mod
#' @export
print.metric <- function(x, ...) {
  cat(toString(x, ...))
}

#' new measure
#'
#' @section Why honest-but-curious?:
#' The returned `descriptor` attribute must not be mutated.
#'
#' @concept mod
#' @param ptr a pointer to a measure
#' @param log call history
new_measure <- function(ptr, log) {
  measure <- function(attr) {
    switch(attr,
      debug = measure_debug(ptr),
      type = measure_type(ptr),
      distance_type = measure_distance_type(ptr),
      descriptor = {
        assert_features("honest-but-curious")
        `_extrinsic_measure_descriptor`(ptr)
      },
      json = jsonlite::toJSON(to_ast(log), pretty = TRUE),
      ptr = ptr,
      log = log,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(measure) <- "measure"
  measure
}

#' @concept mod
#' @export
toString.measure <- function(x, ...) {
  x("debug")
}

#' @concept mod
#' @export
print.measure <- function(x, ...) {
  cat(toString(x, ...))
}

#' new function
#'
#' @concept mod
#' @param ptr a pointer to a function
#' @param log call history
new_function_internal <- function(ptr, log) {
  opendp_function <- function(attr, arg) {
    if (missing(attr) + missing(arg) != 1) {
      stop("expected exactly one of attr or arg", call. = FALSE)
    }

    if (!missing(arg)) {
      return(function_eval(ptr, arg))
    }

    switch(attr,
      json = jsonlite::toJSON(to_ast(log), pretty = TRUE),
      ptr = ptr,
      log = log,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(opendp_function) <- "opendp_function"
  opendp_function
}

#' new privacy profile
#'
#' @concept mod
#' @param ptr a pointer to a privacy profile
new_privacy_profile_internal <- function(ptr) {
  privacy_profile <- function(attr, epsilon, delta) {
    if (missing(attr) + missing(epsilon) + missing(delta) != 2) {
      stop("expected exactly one of attr, epsilon or delta", call. = FALSE)
    }

    if (!missing(epsilon)) {
      return(privacy_profile_delta(ptr, epsilon))
    }

    if (!missing(delta)) {
      return(privacy_profile_epsilon(ptr, delta))
    }

    switch(attr,
      ptr = ptr,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(privacy_profile) <- "privacy_profile"
  privacy_profile
}

#' New privacy guarantee
#'
#' @concept mod
#' @param ptr a pointer to a privacy guarantee
new_privacy_guarantee_internal <- function(ptr) {
  force(ptr)
  privacy_guarantee <- function(attr, epsilon, delta, log_delta, log_delta_at, alpha) {
    if (missing(attr) + missing(epsilon) + missing(delta) + missing(log_delta) + missing(log_delta_at) + missing(alpha) != 5) {
      stop("expected exactly one of attr, epsilon, delta, log_delta, log_delta_at or alpha", call. = FALSE)
    }

    if (!missing(epsilon)) {
      return(privacy_guarantee_delta(privacy_guarantee, as.double(epsilon)))
    }

    if (!missing(delta)) {
      return(privacy_guarantee_epsilon(privacy_guarantee, as.double(delta)))
    }
    if (!missing(log_delta)) {
      return(privacy_guarantee_epsilon_from_log_delta(privacy_guarantee, as.double(log_delta)))
    }
    if (!missing(log_delta_at)) {
      return(privacy_guarantee_log_delta(privacy_guarantee, as.double(log_delta_at)))
    }

    if (!missing(alpha)) {
      return(`_privacy_guarantee_beta`(privacy_guarantee, as.double(alpha)))
    }
    switch(attr,
      ptr = ptr,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(privacy_guarantee) <- "privacy_guarantee"
  privacy_guarantee
}

#' A differential privacy guarantee that can be expressed in multiple ways.
#'
#' Query a guarantee with `guarantee(epsilon = 1.)` to find delta,
#' or `guarantee(delta = 1e-6)` to find epsilon.
#' Use `alpha` to query a lower bound on the type-II error at the given type-I error.
#' Queries also accept sorted numeric vectors (duplicates allowed).
#' Builders return a new guarantee, replacing only the bound of their own kind.
#' All bounds must describe the same privacy relation.
#' An empty guarantee certifies no nontrivial privacy bound.
#' @export
privacy_guarantee <- function() {
  `_new_privacy_guarantee`()
}

#' Attach an (epsilon, delta)-DP bound.
#'
#' The parameters are checked, but you must establish that the bound holds.
#' @param this A privacy guarantee.
#' @param epsilon Finite nonnegative epsilon.
#' @param delta Delta in `[0, 1]`, with zero for pure DP.
#' @export
with_approx_dp <- function(this, epsilon, delta) {
  `_privacy_guarantee_with_approx_dp`(this, epsilon, delta)
}

#' Attach a function that bounds log(delta) at each epsilon.
#'
#' The total delta bound is min(1, exp(log_delta(epsilon)) + delta_slack).
#' @param this A privacy guarantee.
#' @param log_delta A function of a sorted vector of epsilons.
#' @param delta_slack Additive slack specific to this bound.
#'
#' @section Why honest-but-curious?:
#'
#' The callback must implement conservative bounds and be functionally pure:
#'
#' * It must have no side effects or dependence on mutable external state.
#' * It receives nondecreasing epsilons in `[0, infinity]`, including duplicates,
#'   and must return one upper bound on log(delta) per input.
#' * Outputs must be nonincreasing within the batch and lie in `[-infinity, 0]`.
#' * Bounds may depend on the entire batch.
#' * Negative infinity must certify zero delta before adding slack.
#'
#' Only output lengths and ranges are checked.
#'
#' @export
with_log_profile <- function(this, log_delta, delta_slack = 0.) {
  `_privacy_guarantee_with_log_profile`(this, log_delta, delta_slack)
}

#' Attach an RDP bound, with delta zero for ordinary RDP.
#'
#' For tight approximate-DP conversion, RDP bounds should be nondecreasing
#' in alpha and the cumulant `(alpha - 1) * RDP(alpha)` should be convex.
#' Violations may reduce search tightness but do not affect soundness.
#'
#' @param this A privacy guarantee.
#' @param curve A function of a sorted vector of Rényi orders.
#' @param delta Upper bound on excluded probability mass.
#'
#' @section Why honest-but-curious?:
#'
#' The callback must be functionally pure, with no side effects or dependence on
#' mutable external state. It receives sorted finite orders greater than one
#' (including duplicates), and returns conservative nonnegative RDP bounds.
#' All orders must bound the same pair of distributions, in both directions.
#' With positive delta, these are the distributions conditioned on
#' fixed good events of probability at least one minus delta.
#' The bounds may depend on the entire batch. Only lengths and ranges are checked.
#'
#' @export
with_renyiDP <- function(this, curve, delta = 0.) {
  `_privacy_guarantee_with_renyiDP`(this, curve, delta)
}

#' Attach a rho-zCDP bound.
#'
#' Positive delta has the same good-event interpretation as RDP.
#' @param this A privacy guarantee.
#' @param rho Nonnegative zCDP parameter.
#' @param delta Upper bound on excluded probability mass.
#' @export
with_zCDP <- function(this, rho, delta = 0.) {
  `_privacy_guarantee_with_zCDP`(this, rho, delta)
}

#' Attach a Gaussian-DP bound with parameter mu (idealized numerics).
#' @param this A privacy guarantee.
#' @param mu Nonnegative Gaussian-DP parameter.
#' @export
with_gaussianDP <- function(this, mu) {
  `_privacy_guarantee_with_gaussianDP`(this, mu)
}

new_privacy_budget_internal <- function(ptr) {
  force(ptr)
  budget <- function(attr) {
    if (identical(attr, "ptr")) return(ptr)
    stop("unrecognized attribute", call. = FALSE)
  }
  class(budget) <- "privacy_budget"
  budget
}

#' Construct a fixed privacy budget.
#' @param approx_dp Epsilon and delta.
#' @param zCDP Rho and delta.
#' @param renyiDP Order, epsilon and delta.
#' @export
privacy_budget <- function(approx_dp = NULL, zCDP = NULL, renyiDP = NULL) {
  choices <- Filter(Negate(is.null), list(approx_dp = approx_dp, zCDP = zCDP, renyiDP = renyiDP))
  if (length(choices) != 1L) stop("expected exactly one privacy budget", call. = FALSE)
  `_new_privacy_budget`(names(choices)[[1]], as.double(choices[[1]]))
}

#' new queryable
#'
#' @concept mod
#' @param ptr a pointer to a queryable
new_queryable_internal <- function(ptr) {
  queryable <- function(attr, query) {
    if (missing(attr) + missing(query) != 1) {
      stop("expected exactly one of attr or query", call. = FALSE)
    }

    if (!missing(query)) {
      return(queryable_eval(ptr, query))
    }

    switch(attr,
      ptr = ptr,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(queryable) <- "queryable"
  queryable
}


#' new odometer queryable
#'
#' @concept mod
#' @param ptr a pointer to an odometer queryable
new_odometer_queryable_internal <- function(ptr) {
  odometer_queryable <- function(attr, query, d_in) {
    if (missing(attr) + missing(query) + missing(d_in) != 2) {
      stop("expected exactly one of attr, query or d_in", call. = FALSE)
    }

    if (!missing(query)) {
      return(odometer_queryable_invoke(ptr, query))
    }
    if (!missing(d_in)) {
      return(odometer_queryable_privacy_loss(ptr, d_in))
    }

    switch(attr,
      ptr = ptr,
      stop("unrecognized attribute", call. = FALSE)
    )
  }
  class(odometer_queryable) <- "odometer_queryable"
  odometer_queryable
}


#' extract heterogeneously typed keys and values from a hashtab
#'
#' @concept mod
#' @param data a hashtab
#' @param type_name the expected runtime_type of the hashtab
#' @export
hashitems <- function(data, type_name) {
  if (!inherits(data, "hashtab")) {
    stop("Expected hashtab data, got ", class(data), call. = FALSE)
  }
  if (type_name$origin != "HashMap") {
    stop("Expected HashMap type_name, got ", type_name$origin, call. = FALSE)
  }

  keys <- vector(RUST_TO_R[[type_name$args[[1]]$origin]], utils::numhash(data))
  vals <- vector(RUST_TO_R[[type_name$args[[2]]$origin]], utils::numhash(data))
  idx <- 0
  utils::maphash(data, function(k, v) {
    idx <<- idx + 1
    keys[idx] <<- k
    vals[idx] <<- v
  })
  list(keys, vals)
}

#' create an instance of a hashtab from keys and values
#'
#' @concept mod
#' @param keys a vector of keys
#' @param vals a vector of values
#' @export
new_hashtab <- function(keys, vals) {
  if (length(keys) != length(vals)) stop("keys and vals must have the same length", call. = FALSE)
  h <- utils::hashtab()
  mapply(function(k, v) utils::sethash(h, k, v), keys, vals, SIMPLIFY = FALSE)
  h
}

to_str <- function(x, depth) UseMethod("to_str")

#' Convert a format-able value to a string representation
#'
#' @param x value to convert to string
#' @param depth offset from start of string
#' @concept mod
#' @export to_str.default
to_str.default <- function(x, depth) format(x)

#' Convert hashtab to a string representation
#'
#' @param x value to convert to string
#' @param depth offset from start of string
#' @concept mod
#' @export
to_str.hashtab <- function(x, depth = 0L) {
  spacer <- strrep("  ", depth)
  val <- "hashtab(\n"
  utils::maphash(x, function(k, v) {
    val <<- c(val, paste0(spacer, "  ", k, ": ", to_str(v, depth = depth + 1), ",\n"))
  })
  val <- c(val, spacer, ")")
  paste0(val, collapse = "") # nolint: paste_linter
}

CONSTRUCTOR_LOG_KEYS <- list("_type", "name", "module", "kwargs")
new_constructor_log <- function(name, module, kwargs) {
  new_hashtab(CONSTRUCTOR_LOG_KEYS, list(
    unbox2("constructor"),
    unbox2(name),
    unbox2(module),
    kwargs
  ))
}

PARTIAL_LOG_KEYS <- list("_type", "lhs", "rhs")
new_partial_log <- function(lhs, rhs) {
  new_hashtab(PARTIAL_LOG_KEYS, list(
    unbox2("partial_chain"),
    lhs,
    rhs
  ))
}


to_ast <- function(item) {
  if (inherits(item, "scalar")) {
    item
  } else if (inherits(item, c("transformation", "measurement", "domain", "metric", "measure", "function"))) {
    to_ast(item$log)
  } else if (inherits(item, "runtime_type")) {
    unbox2(rt_to_string(item))
  } else if (utils::is.hashtab(item)) {
    # TODO: can jsonlite even write non-string keys?
    out <- list()
    utils::maphash(item, function(k, v) {
      out[[k]] <<- to_ast(v)
    })
    out
  } else if (is.list(item)) {
    lapply(item, to_ast)
  } else if (inherits(item, c("numeric", "character", "integer", "logical"))) {
    list(`_type` = "list", `_items` = item)
  } else {
    item
  }
}


unbox2 <- function(x) {
  if (requireNamespace("jsonlite", quietly = TRUE)) {
    jsonlite::unbox(x)
  } else {
    x
  }
}


#' Find the highest-utility (`d_in`, `d_out`)-close Transformation or Measurement.
#'
#' Searches for the numeric parameter to `make_chain` that results in a computation
#' that most tightly satisfies `d_out` when datasets differ by at most `d_in`,
#' then returns the Transformation or Measurement corresponding to said parameter.
#'
#' See `binary_search_param` to retrieve the discovered parameter instead of the complete computation chain.
#'
#' @concept mod
#' @param make_chain a function that takes a number and returns a Transformation or Measurement
#' @param d_in how far apart input datasets can be
#' @param d_out how far apart output datasets or distributions can be
#' @param bounds a two-element list of optional lower and upper bounds on the input
#'   of `make_chain`; use `NULL` for either bound to infer it
#' @param .T type of argument to `make_chain`, either "float" or "int"; when set,
#'   takes precedence over the type inferred from `bounds`
#' @return a Transformation or Measurement (chain) that is (`d_in`, `d_out`)-close.
#' @export
#' @examples
#' enable_features("contrib")
#' # create a sum transformation over the space of float vectors
#' s_vec <- c(vector_domain(atom_domain(.T = "float", nan = FALSE)), symmetric_distance())
#' t_sum <- s_vec |> then_clamp(c(0., 1.)) |> then_sum()
#'
#' # find a measurement that satisfies epsilon = 1 when datasets differ by at most one record
#' m_sum <- binary_search_chain(\(s) t_sum |> then_laplace(s), d_in = 1L, d_out = 1.)
binary_search_chain <- function(make_chain, d_in, d_out, bounds = NULL, .T = NULL) {
  return(make_chain(binary_search_param(make_chain, d_in, d_out, bounds, .T)))
}


#' Solve for the ideal constructor argument to `make_chain`
#'
#' Searches for the numeric parameter to `make_chain` that results in a computation
#' that most tightly satisfies `d_out` when datasets differ by at most `d_in`.
#'
#' @concept mod
#' @param make_chain a function that takes a number and returns a Transformation or Measurement
#' @param d_in how far apart input datasets can be
#' @param d_out how far apart output datasets or distributions can be
#' @param bounds a two-element list of optional lower and upper bounds on the input
#'   of `make_chain`; use `NULL` for either bound to infer it
#' @param .T type of argument to `make_chain`, either "float" or "int"; when set,
#'   takes precedence over the type inferred from `bounds`
#' @return the parameter to `make_chain` that results in a (`d_in`, `d_out`)-close Transformation or Measurement
#' @export
binary_search_param <- function(make_chain, d_in, d_out, bounds = NULL, .T = NULL) {
  return(binary_search(function(param) {
    make_chain(param)(d_in = d_in, d_out = d_out)
  }, bounds, .T))
}

# Structured diagnostics are copied across the FFI boundary.
.stop_opendp_error <- function(variant, raw_message, backtrace) {
  msg <- paste0("[", variant, "] : ", raw_message)
  if (!is.null(backtrace) && nzchar(backtrace) && backtrace != "backtrace disabled") {
    msg <- paste(msg, backtrace, sep = "\n")
  }
  stop(errorCondition( # nolint: condition_call_linter.
    msg, variant = variant, raw_message = raw_message, backtrace = backtrace,
    class = "opendp_error"
  ))
}

.callback_error_details <- function(e) {
  if (inherits(e, "interrupt")) {
    return(list("Interrupted", "R callback interrupted"))
  }
  scalar <- function(x, default = "") {
    if (is.character(x) && length(x) == 1L && !is.na(x)) unclass(x)[[1L]] else default
  }
  msg <- scalar(conditionMessage(e))
  if (inherits(e, "opendp_error") && is.list(e)) {
    fields <- unclass(e)
    variant <- scalar(fields[["variant"]], NA_character_)
    if (!is.na(variant)) {
      raw_message <- fields[["raw_message"]]
      if (is.null(raw_message) && "raw_message" %in% names(fields)) {
        return(list(variant, NULL))
      }
      return(list(variant, scalar(raw_message, msg)))
    }
  }
  list("FFI", msg)
}

.infer_search_type <- function(predicate, .T = NULL, bounds = NULL) {
  if (!is.null(.T)) {
    return(rt_parse(.T))
  }

  if (!is.null(bounds)) {
    present_bounds <- Filter(Negate(is.null), as.list(bounds))
    if (length(present_bounds) > 0) {
      if (all(vapply(present_bounds, inherits, logical(1), "integer"))) {
        return(rt_parse("int"))
      } else if (all(vapply(present_bounds, inherits, logical(1), "numeric"))) {
        return(rt_parse("float"))
      } else {
        stop("bounds must be either float or int", call. = FALSE)
      }
    }
  }

  probe <- function(v) {
    tryCatch({
      predicate(v)
      NULL
    }, error = function(e) {
      if (inherits(e, "opendp_error") && identical(e$variant, "Interrupted")) {
        stop(e) # nolint: condition_call_linter.
      }
      e
    })
  }
  is_type_error <- function(e) {
    inherits(e, "opendp_error") && identical(e$variant, "Type")
  }

  float_error <- probe(0.)
  if (is.null(float_error)) {
    return(rt_parse("float"))
  }
  int_error <- probe(0L)
  if (is.null(int_error)) {
    return(rt_parse("int"))
  }
  if (!is_type_error(float_error)) {
    return(rt_parse("float"))
  }
  if (!is_type_error(int_error)) {
    return(rt_parse("int"))
  }
  stop("unable to infer type `.T`; pass the type `.T` or bounds", call. = FALSE)
}

#' Find the closest passing value to the decision boundary of `predicate`
#'
#' Missing bounds are inferred. Use `NULL` for either element of `bounds` to
#' conduct a one-sided search, or omit `bounds` to conduct an exponential search.
#'
#' @concept mod
#' @param predicate a monotonic unary function from a number to a boolean
#' @param bounds a two-element list of optional lower and upper bounds on the input
#'   of `predicate`; use `NULL` for either bound to infer it
#' @param .T type of argument to `predicate`, one of float or int; when set,
#'   takes precedence over the type inferred from `bounds`
#' @param return_sign if True, also return the direction away from the decision boundary
#' @return the discovered parameter within the bounds
#' @export
#' @examples
#' binary_search(\(x) x <= -5L, bounds = list(-10L, NULL))
binary_search <- function(predicate, bounds = NULL, .T = NULL, return_sign = FALSE) {
  if (is.null(bounds)) {
    lower <- NULL
    upper <- NULL
  } else {
    if (length(bounds) != 2) {
      stop(
        "bounds must contain exactly two elements; use list(lower, NULL) or list(NULL, upper) for a one-sided search",
        call. = FALSE
      )
    }
    lower <- bounds[[1]]
    upper <- bounds[[2]]
  }
  .T <- .infer_search_type(predicate, .T, bounds)

  result <- `_binary_search`(predicate, lower = lower, upper = upper, .T = .T, return_sign = return_sign)

  if (return_sign) {
    return(c(result[[1]], result[[2]]))
  }
  result
}

exponential_bounds_search <- function(predicate, .T) {
  .T <- .infer_search_type(predicate, .T)

  result <- `_exponential_bounds_search`(predicate, .T = .T)

  if (is.null(result)) {
    return(NULL)
  }
  unlist(result, use.names = FALSE)
}
