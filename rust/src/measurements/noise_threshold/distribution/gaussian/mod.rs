use dashu::{base::Sign, integer::UBig, rational::RBig};
use num::Zero;
use opendp_derive::{bootstrap, proven};

use crate::{
    accuracy::conservative_discrete_gaussian_tail_to_alpha,
    core::{Measure, Measurement, Metric, MetricSpace, PrivacyMap},
    error::Fallible,
    measurements::{
        DiscreteGaussian, MakeNoiseThreshold, NoiseDomain, NoisePrivacyMap,
        NoiseThresholdPrivacyMap, ZExpFamily, nature::Nature, threshold_delta,
    },
    measures::{Approximate, ZeroConcentratedDivergence},
    metrics::{AbsoluteDistance, L01InfDistance, L2Distance, L02InfDistance, majorizing_counts},
    traits::{InfCast, InfSqrt},
};

#[cfg(feature = "ffi")]
pub(crate) mod ffi;

#[cfg(test)]
mod test;

#[bootstrap(
    features("contrib"),
    arguments(threshold(c_type = "void *", rust_type = "TV"), k(default = b"null")),
    generics(
        DI(suppress),
        MI(suppress),
        MO(default = "Approximate<ZeroConcentratedDivergence>")
    ),
    derived_types(TV = "$get_value_type(get_carrier_type(input_domain))")
)]
/// Make a Measurement that uses propose-test-release to release a hashmap of counts.
///
/// This function takes a noise granularity in terms of 2^k.
/// Larger granularities are more computationally efficient, but have a looser privacy map.
/// If k is not set, k defaults to the smallest granularity.
///
/// # Citations
/// * [Rogers23 A Unifying Privacy Analysis Framework for Unknown Domain Algorithms in Differential Privacy](https://arxiv.org/abs/2309.09170)
/// * [CKS20 The Discrete Gaussian for Differential Privacy](https://arxiv.org/abs/2004.00010)
///
/// # Proof Navigation
/// * This constructor delegates to [`MakeNoiseThreshold`] for [`DiscreteGaussian`].
/// * Threshold-specific privacy accounting is implemented by [`NoiseThresholdPrivacyMap`].
/// * See also [`make_noise_threshold`] for the distribution-agnostic entry point.
///
/// # Runtime
/// For an input map with `m` entries, each release performs `O(m)` wrapper work
/// plus one discrete-Gaussian draw per entry.
///
/// # Utility
/// If an item's value is separated from the threshold by margin `g`,
/// the probability of thresholding it incorrectly decays subgaussianly as
/// `O(exp(-(g / scale)^2))` up to constants from the discrete Gaussian tail bound.
///
/// # Arguments
/// * `input_domain` - Domain of the input.
/// * `input_metric` - Metric for the input domain.
/// * `scale` - Gaussian noise scale parameter (the standard deviation of the corresponding continuous Gaussian distribution).
/// * `threshold` - Retain noisy values strictly beyond this threshold in its signed direction, before rounding or saturation to the output type.
/// * `k` - The noise granularity in terms of 2^k.
///
/// # Generics
/// * `DI` - Input Domain.
/// * `MI` - Input Metric.
/// * `MO` - Output Measure.
pub fn make_gaussian_threshold<DI: NoiseDomain, MI: Metric, MO: 'static + Measure>(
    input_domain: DI,
    input_metric: MI,
    scale: f64,
    threshold: DI::Atom,
    k: Option<i32>,
) -> Fallible<Measurement<DI, MI, MO, DI::Carrier>>
where
    DiscreteGaussian: MakeNoiseThreshold<DI, MI, MO, Threshold = DI::Atom>,
    (DI, MI): MetricSpace,
{
    DiscreteGaussian { scale, k }.make_noise_threshold((input_domain, input_metric), threshold)
}

#[proven(
    proof_path = "measurements/noise_threshold/distribution/gaussian/MakeNoiseThreshold_for_DiscreteGaussian.tex"
)]
impl<DI: NoiseDomain, MI: Metric, MO: 'static + Measure> MakeNoiseThreshold<DI, MI, MO>
    for DiscreteGaussian
where
    (DI, MI): MetricSpace,
    DI::Atom: Nature,
    <DI::Atom as Nature>::RV<2>: MakeNoiseThreshold<DI, MI, MO, Threshold = DI::Atom>,
{
    type Threshold = DI::Atom;
    fn make_noise_threshold(
        self,
        input_space: (DI, MI),
        threshold: DI::Atom,
    ) -> Fallible<Measurement<DI, MI, MO, DI::Carrier>> {
        DI::Atom::new_distribution(self.scale, self.k)?.make_noise_threshold(input_space, threshold)
    }
}

#[proven(
    proof_path = "measurements/noise_threshold/distribution/gaussian/NoiseThresholdPrivacyMap_for_ZExpFamily2.tex"
)]
impl
    NoiseThresholdPrivacyMap<
        L02InfDistance<AbsoluteDistance<RBig>>,
        Approximate<ZeroConcentratedDivergence>,
    > for ZExpFamily<2>
{
    fn noise_threshold_privacy_map(
        &self,
        _input_metric: &L02InfDistance<AbsoluteDistance<RBig>>,
        output_measure: &Approximate<ZeroConcentratedDivergence>,
        threshold: UBig,
    ) -> Fallible<
        PrivacyMap<L02InfDistance<AbsoluteDistance<RBig>>, Approximate<ZeroConcentratedDivergence>>,
    > {
        let noise_privacy_map =
            self.noise_privacy_map(&L2Distance::default(), &output_measure.0)?;
        let ZExpFamily { scale } = self.clone();

        Ok(PrivacyMap::new_fallible(
            move |(l0, l2, li): &(u32, RBig, RBig)| {
                let (Sign::Positive, li) = li.floor().into_parts() else {
                    return fallible!(
                        FailedMap,
                        "l-infinity sensitivity ({li}) must be non-negative"
                    );
                };

                let l2 = (l2.clone()).min(&li * RBig::try_from(f64::from(*l0).inf_sqrt()?)?);
                let li = li.min(l2.floor().into_parts().1);
                let rho = noise_privacy_map.eval(&l2)?;

                if l2.is_zero() {
                    return Ok((0.0, 0.0));
                }

                if scale.is_zero() {
                    return Ok((f64::INFINITY, 1.0));
                }

                if li > threshold {
                    return fallible!(
                        FailedMap,
                        "threshold ({threshold}) must not be smaller than l-infinity sensitivity {li}"
                    );
                }

                // Relax the L2 constraint to an integer L1 bound.
                let l1 = (l2 * RBig::try_from(f64::from(*l0).inf_sqrt()?)?)
                    .floor()
                    .into_parts()
                    .1;
                let delta = threshold_delta(*l0, l1, li, threshold.clone(), |tail| {
                    conservative_discrete_gaussian_tail_to_alpha(scale.clone(), tail)
                })?;
                Ok((rho, delta))
            },
        ))
    }
}

#[proven(
    proof_path = "measurements/noise_threshold/distribution/gaussian/NoiseThresholdPrivacyMap_L01Inf_for_ZExpFamily2.tex"
)]
impl
    NoiseThresholdPrivacyMap<
        L01InfDistance<AbsoluteDistance<RBig>>,
        Approximate<ZeroConcentratedDivergence>,
    > for ZExpFamily<2>
{
    fn noise_threshold_privacy_map(
        &self,
        _input_metric: &L01InfDistance<AbsoluteDistance<RBig>>,
        _output_measure: &Approximate<ZeroConcentratedDivergence>,
        threshold: UBig,
    ) -> Fallible<
        PrivacyMap<L01InfDistance<AbsoluteDistance<RBig>>, Approximate<ZeroConcentratedDivergence>>,
    > {
        let scale = self.scale.clone();
        if scale < RBig::ZERO {
            return fallible!(MakeMeasurement, "scale ({scale}) must be non-negative");
        }
        Ok(PrivacyMap::new_fallible(
            move |(l0, l1, li): &(u32, RBig, RBig)| {
                let (Sign::Positive, l1) = l1.floor().into_parts() else {
                    return fallible!(FailedMap, "l1 sensitivity must be non-negative");
                };
                let (Sign::Positive, li) = li.floor().into_parts() else {
                    return fallible!(FailedMap, "l-infinity sensitivity must be non-negative");
                };
                let s = l1.min(&li * *l0);
                let b = li.min(s.clone());
                if s.is_zero() {
                    return Ok((0., 0.));
                }
                if scale.is_zero() {
                    return Ok((f64::INFINITY, 1.));
                }
                let (q, r) = majorizing_counts(s.clone(), b.clone());
                let squared = RBig::from(q * &b * &b + &r * &r);
                let rho = f64::inf_cast(squared / (RBig::from(2) * &scale * &scale))?;
                let delta = threshold_delta(*l0, s, b, threshold.clone(), |tail| {
                    conservative_discrete_gaussian_tail_to_alpha(scale.clone(), tail)
                })?;
                Ok((rho, delta))
            },
        ))
    }
}
