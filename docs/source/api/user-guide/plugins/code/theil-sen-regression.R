# enable-features
library(opendp)
enable_features("contrib", "honest-but-curious")

input_domain <- user_domain(
  identifier = "DataFrame2Domain",
  member = function(x) {
    is.data.frame(x) && ncol(x) == 2L && all(vapply(x, is.numeric, logical(1L)))
  }
)
metric <- symmetric_distance()
residual_domain <- vector_domain(atom_domain(.T = f64, nan = FALSE))
measure <- max_divergence()
# /enable-features


# pairwise-slopes
pairwise_slopes <- function(data) {
  # For illustration only: R's default RNG is not cryptographically secure.
  indices <- sample.int(nrow(data))
  midpoint <- nrow(data) %/% 2L
  first <- data[indices[seq_len(midpoint)], , drop = FALSE]
  second <- data[indices[midpoint + seq_len(midpoint)], , drop = FALSE]
  dx <- second[[1L]] - first[[1L]]
  dy <- second[[2L]] - first[[2L]]
  valid <- !is.na(dx) & dx != 0.0
  slopes <- dy[valid] / dx[valid]
  slopes[is.finite(slopes)]
}
slopes <- make_user_transformation(
  input_domain = input_domain,
  input_metric = metric,
  output_domain = residual_domain,
  output_metric = metric,
  function_ = pairwise_slopes,
  stability_map = function(d) 2L * d
)
# /pairwise-slopes


# residuals
make_residuals <- function(slope, bounds) {
  make_user_transformation(
    input_domain = input_domain,
    input_metric = metric,
    output_domain = residual_domain,
    output_metric = metric,
    function_ = function(data) {
      values <- data[[2L]] - slope * data[[1L]]
      values[is.na(values) | values == -Inf] <- bounds[[1L]]
      values[values == Inf] <- bounds[[2L]]
      values
    },
    stability_map = function(d) d
  )
}
# /residuals


# mechanism
slope_bounds <- c(-5., 5.)
intercept_bounds <- c(-10., 10.)
slope_measurement <- slopes |>
  then_private_quantile(
    measure,
    candidates = seq(slope_bounds[[1L]], slope_bounds[[2L]], length.out = 100L),
    alpha = 0.5,
    scale = 1.
  )
residual_median <- c(residual_domain, metric) |>
  then_private_quantile(
    measure,
    candidates = seq(intercept_bounds[[1L]], intercept_bounds[[2L]], length.out = 100L),
    alpha = 0.5,
    scale = 1.
  )
compositor <- make_adaptive_composition(
  input_domain = input_domain,
  input_metric = metric,
  output_measure = measure,
  d_in = 1L,
  d_mids = c(slope_measurement(d_in = 1L), residual_median(d_in = 1L))
)
compositor(d_in = 1L)
# /mechanism


# release
x <- rnorm(100L)
y <- 2.0 * x + 1.0 + rnorm(100L, sd = 0.5)
queryable <- compositor(arg = data.frame(x, y))
slope <- queryable(query = slope_measurement)
intercept <- queryable(query = make_chain_mt(
  residual_median, make_residuals(slope, intercept_bounds)
))
c(slope, intercept)
# /release
