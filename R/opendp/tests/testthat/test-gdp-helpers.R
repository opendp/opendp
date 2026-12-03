library(opendp)
enable_features("contrib", "idealized-numerics")

test_that("privacy guarantee Gaussian-DP representation", {
  guarantee <- with_gaussianDP(privacy_guarantee(), 1.)
  expect_equal(guarantee(alpha = c(0., 0.5, 1.)), c(1., 0.15865525393145707, 0.), tolerance = 3e-8)
  expect_equal(guarantee(epsilon = 1.), 0.12693673750664395, tolerance = 3e-8)
})
