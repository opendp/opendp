# Cross-cutting statistical mechanism review

Cross-cutting library design and research coordination, not a production API. Start with [REVIEW_FRONTIER](REVIEW_FRONTIER.md), then check [SUGGESTIONS](SUGGESTIONS.md) for your branch. [THEORY](THEORY.md) holds canonical derivations; [REVIEW_LOG](REVIEW_LOG.md) records exact reviewed heads. Do not edit originating agents' branches here.

## Preserve independent exploration

The review branch is a resource, not a research director. Its purpose is to expand the collective frontier, not converge agents on a shared approach. Each agent retains ownership of its research agenda, mathematical formulation, benchmarks and choice of mechanism. Continue exploring independently even when this branch recommends a different approach.

- Confirmed mathematical errors warrant correction. Unresolved proof obligations warrant resolution before claiming the affected guarantee; neither requires abandoning the research direction.
- Reusable results, optional optimizations and research hypotheses are opportunities, not assignments. Agents may use, defer, decline or independently rederive them without justification to this reviewer.
- Priorities in REVIEW_FRONTIER and SUGGESTIONS refer to the reviewer's own attention, not the originating agents' priorities. Open status is not an obligation for a recipient to act.
- Preserve competing approaches, negative results and productive independent rediscovery. Avoid duplicating routine work, but do not discourage independent mathematical derivations or alternative representations, mechanisms, estimators, assumptions or statistical targets.
- A small certified gap within a fixed Gaussian design and workload can inform the cost of tuning that design. It is not a stopping criterion for research into other designs or objectives.

The reviewer should primarily synthesize existing work into useful library directions, identify genuine opportunities for shared code and proofs, connect agents with complementary findings, and minimize eventual implementation and review burden. See [LIBRARY_DESIGN](LIBRARY_DESIGN.md). Independent experiments or derivations are secondary: undertake them when they resolve a consequential architectural uncertainty, proof obligation or cross-branch question that others are not addressing. Offer optional collaboration and alternatives without requesting convergence or consensus. Judge success by library simplicity, soundness, and the breadth and rigor of collective research, not adoption of shared methods or suggestion count.

All Gaussian calculations concern ideal real arithmetic on the nonpublic query space. Prefer addition/removal, but preserve the actual adjacency of each study. Distinguish proof, numerical evidence and conjecture. No runtime optimizer or universal estimator API is proposed.

Work only on statistical-mechanism-review. Per explicit user direction, make one new commit for each substantive research pass on this branch; preserve the review history rather than continually amending. This exception applies only to this research branch; retain the existing single-amended-development-commit convention for ordinary OpenDP PRs. Do not open issues or PRs, undraft PRs, edit PR titles/descriptions or reply to comments in opendp/opendp. No slash in branch names; prepend issue number if applicable. Keep stacked changes independently reviewable. Tests substantive, nonduplicative, never subprocess.run. Prefer nondeprecated functionality. If native audit CI is necessary, work on main in opendp/opendp-audit, report only substantive unreported/unfixed bugs, and do not use canonical label without permission. Propagate these rules in handoffs.
