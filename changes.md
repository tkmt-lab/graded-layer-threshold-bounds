# Responses to the independent reader

Version 1.0.0 · 2026-12-23

The reader examined the five claims and reran the Python checks before these edits. Line numbers refer to the files in this version. The theorem, proposition, proofs, numerical tables and Lean declarations are unchanged.

| Item | Response | Location |
|---|---|---|
| H1 | Added the version and release date to the article and release materials. Recorded the independent AI reading separately from human peer review. Updated the claim digest and included this table in the inventory. | `paper.tex:28`, `README.md:3`, `README.md:46`, `CHANGELOG.md:1-3`, `PROVENANCE.json:4`, `PROVENANCE.json:31-32`, `VERIFICATION-RECORD.md:17-19`, `claims.json:82`, `check_packet.py:16`, `check_packet.py:79`, `MANIFEST.sha256:15` |
| L1 | Corrected the comment on the two remainder hypotheses. Proposition 2 supplies both estimates. | `formal/Cubic.lean:71-73` |
| L2 | Linked the weaker bounds used in the conditional implication to the strict bound in equation (12). | `paper.tex:521-525`, `VERIFICATION-RECORD.md:25` |
| L3 | Credited the earlier Névot–Croce approximation as identified by Bagrets, Kravtsov and Ustinov on page 2. | `paper.tex:237-239` |
| L4 | Specified the limits of the comparison with Lekner. The 1982 and 1984 comparisons cover the abstracts only. | `paper.tex:247-253`, `SOURCES.md:3` |
| L5 | Clarified that the paper makes no claim of optimality for the uniform constants. | `paper.tex:100` |
| L6 | Defined the amplitude perturbation in the stationary equation at fixed flux and chemical potential. | `paper.tex:378-381` |
| L7 | Added the authors’ initials to references [1] and [2]. | `paper.tex:560`, `paper.tex:564` |
| L8 | Listed both licenses and the release date. The citation file describes the supporting software and gives the article as the preferred citation. The license notice specifies the terms for each component. | `CITATION.cff:3-4`, `CITATION.cff:13-29`, `LICENSE-NOTICE.txt:1` |
| L9 | Replaced the letter codes with the subjects of the checks in the table and the accompanying paragraph. | `VERIFICATION-RECORD.md:7-15` |
| L10 | Corrected the spelling of the title for Michel and Parentani (2015), entry MP2. | `SOURCES.md:18` |
| L11 | On 2026-12-22, Lean 4.35.0 type-checked seven declarations on cubic algebra and conditional width bounds. Each depends only on propext, Classical.choice and Quot.sound. Neither the family theorem nor the cubic remainder bound is formalized. The README gives the command for a separate type check with Std. | `README.md:42`, `paper.tex:532-533`, `VERIFICATION-RECORD.md:25`, `claims.json:65` |

## Changes from the pre-release prior-art review

Section 2 now credits Loran and Mostafazadeh for the half-line reflection amplitude with a Robin boundary condition through second order. Section 2.3 identifies the inward derivative that represents exterior decay in their equations (59)–(61). The centre condition and the equal-area reference determine how we use that amplitude. The phase entry in `claims.json` cites these equations alongside (49)–(51). We leave open whether their coefficient bounds in (46) also yield an explicit cubic error constant for the half-width.

We cite the abstracts of Lekner (1982, 1984). We did not read the full papers or his books, and we have not identified his length with the spread of our profile. We also cite Jiang and Lin (1987) for their second-order dispersion expansion at linearly graded interfaces in a superlattice. [Source notes](SOURCES.md) distinguish these readings from the original survey. The limited comparison establishes no priority.

An internal reader suggested comparing the uniform bounds with the elementary estimate for the equal-area step. The note after Theorem 1 gives the cutoff for each side and the symmetric cubic example (`paper.tex:102-118`).

An internal reader drew attention to two earlier papers. Section 2 now credits Wünsche (2021) for the interface position and moment corrections, and Section 3 credits Lekner and Dorf (1987) for the cubic interpolation and third-order transfer matrix.
