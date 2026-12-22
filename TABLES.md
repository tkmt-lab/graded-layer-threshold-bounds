# Reading the rational checks

## Finite transfer table

The columns of replay/numerical.tsv give the shape, e, quadratic coefficient, w, H, (H−atan(2))/w², R and R/w³. The last four entries are rounded separately to 18 decimal places. All 120 must match. The five inner-origin polynomials, in row order as specified by PROFILES in replay/check_table.py, are 3/2, −1+5t, −1+15t²−10t³, −1+50t³−75t⁴+30t⁵ and −1+5t². Widths are 1 divided by 2, 4, 16, 64, 256 and 1024.

The generator integrates the equal-area moment, checks it against the first two phase coefficients, then evaluates the inward Picard polynomial through order 36. In the scaled norm of Section 1, successive omitted terms are bounded by a geometric sequence with ratio below 1/2. Twice the first majorant term suffices. Angle differences use the tangent subtraction formula, outward rounding on a grid of spacing 10^−45 and 100 alternating arctangent terms with the next term bounding the tail. Both endpoints must round to the same decimal. A second outward Taylor calculation checks the quadratic profile. These finite checks do not establish the uniform theorem.

## Table 1

In replay/certificate.json the list q_ascending is for the **inward** variable s. For each box the table uses w, lower_det[0] and the negative of upper_det[1]. The entries enclose the scaled determinants after adding the analytic tail in Section 3 and rounding outwards. The JSON stores rational quantities as strings. replay/verify.py recomputes the degree-12 polynomials, cancels the first three coefficients, encloses the rest by interval Horner evaluation and checks the tail, coverage and both strict margins. The first box includes zero by analytic extension. Multiplying by w³ preserves strict signs only at positive widths.

replay/check.py regenerates the computed block between the markers in paper.tex and checks selected formula strings. It also tests q=0 at w=1/8 and steps at w=1/2. A textual match cannot verify the surrounding argument or typesetting.
