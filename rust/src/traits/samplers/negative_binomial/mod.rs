use super::{sample_bernoulli_rational, sample_geometric_exp_fast};
use crate::{error::Fallible, traits::CastInternalRational};
use dashu::{integer::UBig, rational::RBig};

#[cfg(test)]
mod test;

/// Sample the Papernot--Steinke truncated negative-binomial family D_{eta,gamma},
/// including the logarithmic (eta=0) and geometric (eta=1) laws.
///
/// # Proof Definition
/// For rational -1 < eta <= 1 and x > 0, sample on the positive integers
/// with mass proportional to exp(-x*k) times
/// product_{i=1}^{k-1} (i+eta)/(i+1), or return an entropy error.
/// Here gamma = 1 - exp(-x).
///
/// A positive geometric proposal has mass proportional to exp(-x*k).
/// For negative eta, a tilted Sibuya proposal avoids excessive rejection.
/// Each acceptance factor is in (0,1]; their product telescopes to 1/k
/// at eta=0 and is identically one at eta=1.
pub(crate) fn sample_truncated_negative_binomial_rational(eta: RBig, x: RBig) -> Fallible<UBig> {
    debug_assert!(eta > -RBig::ONE && eta <= RBig::ONE);
    debug_assert!(x > RBig::ZERO);
    if eta == RBig::ONE {
        return Ok(sample_geometric_exp_fast(x)? + UBig::ONE);
    }

    if eta == RBig::ZERO {
        loop {
            let k = sample_geometric_exp_fast(x.clone())? + UBig::ONE;
            if sample_bernoulli_rational(RBig::from_parts(1.into(), k.clone()))? {
                return Ok(k);
            }
        }
    }

    if eta < RBig::ZERO {
        let a = -eta.clone();
        // The geometric envelope needs q/gamma factor trials on average;
        // the Sibuya envelope needs E[K]/a hazard trials. Their ratio is
        // gamma^(-a) - 1. The float comparison only chooses an exact algorithm.
        let rate = f64::from_rational(x.clone());
        let shape = f64::from_rational(a.clone());
        let log_gamma = (-(-rate).exp_m1()).ln();
        if -shape * log_gamma > std::f64::consts::LN_2 {
            return sample_tilted_sibuya(a, x);
        }
    }

    // Start with (1+eta)/2, then increment both by the common denominator.
    let (numer, step) = (eta + RBig::ONE).into_parts();
    let numer = numer.into_parts().1;
    let denom = step.clone() * UBig::from(2u8);
    loop {
        let k = sample_geometric_exp_fast(x.clone())? + UBig::ONE;
        let mut numerator = numer.clone();
        let mut denominator = denom.clone();
        let mut i = UBig::ONE;
        while i < k {
            let p = RBig::from_parts(numerator.clone().into(), denominator.clone());
            if !sample_bernoulli_rational(p)? {
                break;
            }
            numerator += &step;
            denominator += &step;
            i += UBig::ONE;
        }
        if i == k {
            return Ok(k);
        }
    }
}

// For a = -eta in (0,1), the Sibuya hazard at k is a/k. A positive
// geometric cutoff supplies the exponential tilt: survival to k contributes
// exp(-x*(k-1)). Restart on exhausting the cutoff.
fn sample_tilted_sibuya(a: RBig, x: RBig) -> Fallible<UBig> {
    loop {
        let cutoff = sample_geometric_exp_fast(x.clone())? + UBig::ONE;
        let mut k = UBig::ONE;
        while k <= cutoff {
            if sample_bernoulli_rational(a.clone() / &k)? {
                return Ok(k);
            }
            k += UBig::ONE;
        }
    }
}
