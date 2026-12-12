# Selection accounting

Papernot and Steinke, [Hyperparameter Tuning with Rényi Differential Privacy](https://arxiv.org/abs/2110.03620), Definition 1, Corollary 3; Liu and Talwar, [Private Selection from Private Candidates](https://arxiv.org/abs/1811.07971), Theorem 3.1.

The exact positive geometric proposal, with mass proportional to exp(-x k), is accepted with probability product_{i=1}^{k-1} (i+eta)/(i+1). For eta=0 this telescopes to 1/k, and for eta=1 it is one. Normalizing yields Definition 1 for -1 < eta <= 1. For negative eta, a Sibuya hazard a/k with a=-eta and an independent positive geometric cutoff yields the same mass: survival to k contributes exp(-x(k-1)) times product_{i=1}^{k-1}(1-a/i), followed by a/k. Restart on reaching the cutoff without acceptance. This avoids the geometric envelope's divergent rejection cost as gamma approaches zero. The floating-point comparison between envelopes affects performance only. The mean decreases with x by exponential tilting; the search returns a certified passing endpoint. The sampler and accountant share the same x, and the requested mean bounds the actual expectation. All arithmetic enclosures use SInterval.


For non-geometric threshold selection, rank by a binary passing score and independent tie-breakers. Exchangeability gives the first passing release the same law as a uniformly chosen passing release; discard it if none passes.
