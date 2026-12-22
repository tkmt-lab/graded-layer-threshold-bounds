# A uniform error bound for the quadratic approximation to a static threshold in nondecreasing layers

Version 1.0.0 · 2026-12-23

For every fixed nondecreasing profile in [-1,4] and every real 0<w<=1/2, the first even, nodeless static branch of the mirrored problem (core -1, exterior 4) has equal-area half-width H=atan(2)+2 Var(T) w^2+R with -40 w^3/81 <= R <= 4 w^3/27.
The uniform bounds tighten both ends of the elementary interval 0 <= H-atan(2) <= (5/2) Var(T) w^2 exactly when w < (27/8) Var(T). The quadratic correction can be recovered from known scattering formulas by fixing the phase origin and imposing centre symmetry and exterior decay. The symmetric cubic has coefficient 1/10 and -w^3/32<R<0.

Run from a clean distribution with Python 3.12 and its standard library.

```sh
python3 -B check_packet.py
```

The last line should be `OK 5 claims, 30 rows, 120 values, 4 closed boxes and manifest`.

## Reading the result

Use [Section 1](paper.pdf) for the branch and proof. The step is at fraction e=(4−∫q)/5 from the inner edge and T has the right-continuous distribution function (q+1)/5 on the layer, completed at the endpoints. The coefficient can thus be calculated even for jumps. The example q=0 gives positive error at w=1/8. See [claims](claims.json) for assumptions and proof locations.

We thank Bagrets, Kravtsov and Ustinov for the reflection formulas, Loran and Mostafazadeh for the film transfer expansion, Michel and Parentani for the acoustic step threshold, Wünsche for the moment conditions at an interface, and Lekner and Dorf for the cubic transfer matrix. [Source locations](SOURCES.md) accompany Sections 2 and 3.

## Reproduction

```sh
python3 -OB check_packet.py
python3 -B replay/check.py
python3 -B replay/check_table.py
python3 -B replay/verify.py --attack
python3 -B replay/verify.py --emit
python3 -B replay/check.py --emit-tex
sha256sum -c MANIFEST.sha256
```

The two emit commands print the certificate and computed TeX block. The table generator prints TSV. See [TABLES.md](TABLES.md) for the comparisons. Use an empty build directory outside the distribution for LaTeX with geometry, AMS packages, booktabs and hyperref.

```sh
build=$(mktemp -d)
cp paper.tex "$build/"
(cd "$build" && pdflatex -halt-on-error paper.tex && pdflatex -halt-on-error paper.tex && pdflatex -halt-on-error paper.tex)
```

On 2026-12-22, Lean 4.35.0 with bundled Std type-checked all seven declarations in `formal/Cubic.lean`. Each depends only on `propext`, `Classical.choice` and `Quot.sound`. To repeat the check, run `lean formal/Cubic.lean`.

## Scope

No claim of optimality, priority, general decay ratios, nonmonotone layers, larger widths, dynamics, a fit to smooth trials or full formal verification. The seven Lean declarations concern cubic algebra and conditional width bounds. Neither the family theorem nor the cubic remainder bound is formalized. The [verification record](VERIFICATION-RECORD.md) separates the proof from finite checks. The source survey is selective. An independent AI reader re-derived the five claims and reran the Python checks before the [editorial changes](changes.md). Human peer review remains outstanding.

## Responsibility and reuse

AI agents assisted with derivations, source comparison and interval verification. Codex prepared the text and replay materials. Tatsuhiko Takimoto takes responsibility for the content.

Code including Lean and CI is under [Apache-2.0](LICENSE). The article, prose and data are under [CC BY 4.0](CC-BY-4.0.txt). See [license notice](LICENSE-NOTICE.txt).
