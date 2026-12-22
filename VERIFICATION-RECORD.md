# Verification record

## What was compared

Two groups of AI workers tackled the same static problem independently of the manuscript derivation. In each round the first stage was blind to the proposed solution. The workers fixed their answers before any second-stage comparison with disclosed material. Only the first stage was blind.

| Question | First round | Second round |
|---|---|---|
| Area and shape dependence | first stage only | first stage only |
| Branch and uniform remainder | both stages | both stages |
| Finite transfer | first stage only | both stages |
| Reflection phase and transfer | both stages | both stages |
| Acoustic length conventions | both stages | both stages |

Both rounds supported the two uniform inequalities in Section 1. In the second round, the finite transfer check reproduced all 30 rows and 120 rounded values after disclosure. The reflection calculation required the phase reference, centre condition and exterior decay. The acoustic comparison distinguished the supersonic half-length from the equal-area position.

## Independent reading

On 22 December 2026 an independent AI reader re-derived the five claims from the manuscript and claim list, recording the conclusions before running the Python checks in both modes. For the formal claim the reader checked the conditional implication by hand. This reading preceded the [editorial changes](changes.md) for version 1.0.0. Human peer review remains outstanding.

## How to check the limits

Read Section 1 for the quadrant argument and uniform estimates. The finite examples cannot control arbitrary profiles. The positive q=0 example and strict negative cubic error exclude a universal error sign. Read Section 3 for the determinant identity, analytic majorant and relation to the selected branch before replaying Table 1 as described in TABLES.md.

On 2026-12-22, the official Lean 4.35.0 release with bundled Std type-checked all seven declarations in `formal/Cubic.lean` (namespace `CubicLayer`). The command `lean -j1 formal/Cubic.lean` exited with status 0 and no warnings. For each declaration, `#print axioms` listed only `propext`, `Classical.choice` and `Quot.sound`. Python compares theorem names and three rational moments (1/20, 1/126, 1/63). The width implications assume an expansion and two-sided estimates that follow from Proposition 2. Neither the cubic remainder bound nor the family theorem is formalized.

SOURCES.md lists the survey of 21 December 2026 and the follow-up readings of 22 December (UTC). The replay checks neither the cited PDFs nor priority. File hashes detect changes relative to the supplied inventory. They cannot authenticate the distribution itself.

AI agents assisted with literature comparisons, derivations and interval checks. Codex drafted the paper and assembled the replay. Tatsuhiko Takimoto takes responsibility for the content.
