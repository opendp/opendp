library(opendp)
enable_features("contrib")

test_that("private candidate selectors support threshold and best-of-k", {
  space <- c(vector_domain(atom_domain(.T = "f64")), symmetric_distance())

  m_count <- space |>
    then_count() |>
    then_laplace(scale = 2.0)

  m_sum <- space |>
    then_impute_constant(0.0) |>
    then_clamp(c(0.0, 100.0)) |>
    then_sum() |>
    then_laplace(scale = 200.0)

  m_scored_candidate <- make_composition(list(m_count, m_sum))

  m_threshold <- make_select_private_candidate_at_least(
    m_scored_candidate,
    mean_repetitions = 100.0,
    min_score = 23.0
  )

  release <- m_threshold(arg = rep(10.0, 100))
  expect_type(release, "list")
  expect_length(release, 2L)
  expect_gte(release[[1]], 23.0)
  expect_type(release[[2]], "double")
  expect_equal(m_threshold(d_in = 1L), 2 * m_scored_candidate(d_in = 1L))

  m_best <- make_select_private_candidate_best(
    m_scored_candidate,
    mean_repetitions = 2.0,
    distribution = "negative_binomial",
    eta = 0.5
  )

  m_legacy <- make_select_private_candidate(
    m_scored_candidate,
    stop_probability = 0.5,
    threshold = 23.0
  )
  expect_equal(m_legacy(d_in = 1L), 2 * m_scored_candidate(d_in = 1L))

  release_best <- m_best(arg = c(10.0, 12.0, 15.0))
  expect_type(release_best, "list")
  expect_length(release_best, 2L)
  expect_type(release_best[[1]], "double")
  expect_type(release_best[[2]], "double")
})
