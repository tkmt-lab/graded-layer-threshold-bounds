"""Compare the paper with bundled records, exact transfer and the cubic certificate."""
import argparse
from fractions import Fraction as F
from pathlib import Path
import re
import subprocess
import sys

from verify import strict_json, same_schema

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TABLE = HERE / "numerical.tsv"
INTERVAL = HERE
NAMES = {"constant": "K", "linear": "L", "cubic": "S3", "quintic": "S5", "quadratic": "Q"}
WIDTHS = ("1/2", "1/4", "1/16", "1/64", "1/256", "1/1024")
KEYS = {(name, w) for name in NAMES for w in WIDTHS}
HEADER = "shape\te\tc2\tw\tH\t(H-alpha)/w^2\tR\tR/w^3"
LO = -20 * F(4, 27) / 6
HI = 3 * F(4, 27) / 3


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def parse_table(raw):
    lines = raw.splitlines()
    require(len(lines) > 1, "empty table")
    require(lines[0] == HEADER, "header")
    rows = {}
    for line in lines[1:]:
        fields = line.split("\t")
        require(len(fields) == 8, "columns")
        name, pos, coef, width, *values = fields
        key = name, width
        require(key in KEYS, "unregistered shape or width")
        require(key not in rows, "duplicate row")
        for x in (pos, coef):
            require(re.fullmatch(r"[1-9]\d?/[1-9]\d?", x) and str(F(x)) == x, "fraction")
        require(0 < F(pos) < 1 and 0 < F(coef) <= F(1, 2), "coefficient range")
        for j, x in enumerate(values):
            sign = "" if j < 2 else "-"
            require(re.fullmatch(sign + r"[0-9]\.[0-9]{18}", x), "decimal format")
        h, quotient, rem, scaled = map(F, values)
        w = F(width)
        # These signs are specific to this finite table.
        require(1 < h < 2 and 0 < quotient <= 1 and LO*w**3 < rem < 0
                and LO < scaled < 0, "table range")
        if name == "cubic":
            require(-F(1, 32) < scaled and -w**3/32 < rem, "cubic range")
        rows[key] = (pos, coef, *values)
    require(rows.keys() == KEYS, "missing row")
    return rows


def run(script, *args, data=None):
    mode = "-OB" if sys.flags.optimize else "-B"
    proc = subprocess.run([sys.executable, mode, str(script), *args], input=data,
                          capture_output=True, text=True, cwd=ROOT)
    require(proc.returncode == 0 and not proc.stderr,
            f"{script.name} failed {proc.returncode} {proc.stdout[-160:]} {proc.stderr[-160:]}")
    return proc.stdout


def certificate(path):
    cert = strict_json(path.read_bytes().decode("utf-8"))
    verifier = INTERVAL / "verify.py"
    generated = strict_json(run(verifier, "--emit"))
    same_schema(cert, generated)
    end = F(0)
    for box in cert["boxes"]:
        left, right = map(F, box["w"])
        require(left == end < right <= F(1, 2), "coverage")
        lo, hi = map(F, box["lower_det"])
        neg_lo, neg_hi = map(F, box["upper_det"])
        require(0 < lo <= hi and neg_lo <= neg_hi < 0, "margin")
        require(F(box["tail_after_factoring"]) == F(6561, 8)*(right/2)**10, "tail")
        end = right
    require(end == F(1, 2), "endpoint")
    require(cert["c2"] == "1/10" and cert["R_per_w3"] == ["-1/32", "0"], "cubic data")
    require(cert == generated, "certificate differs from exact regeneration")
    run(verifier, str(path.resolve()))
    return cert


def compare_tables(raw, rows):
    regenerated = run(HERE / "check_table.py")
    require(parse_table(regenerated) == rows and regenerated == raw, "transfer table")
    print("transfer rows=30 cells=120 differences=0")


def attack():
    # Constant q=0. Subtract the two acute angles before bounding atan.
    w = F(1, 8)
    slope = 2 / (1 + 2*w)
    x = (2 - slope) / (1 + 2*slope)
    offset = F(4, 5)*w - F(8, 25)*w*w
    low = offset - (x - x**3/3 + x**5/5)
    high = low + x**7/7
    require((x, offset) == (F(2, 21), F(19, 200)) and 0 < low < high < HI*w**3,
            "constant layer sign")
    print(f"q=0 w={w} R in [{low},{high}] vs cubic R<0")
    # For a step the phase speed is 0 on the exterior part and -1 in
    # the core per inward distance. Test the area shift at the closed end.
    for position in (F(0), F(2, 3), F(1)):
        e = (4 - (-position + 4*(1-position))) / 5
        da = -position * F(1, 2)
        require(da + e*F(1, 2) == 0 and position == e, "step")
    print("step w=1/2 e=0,2/3,1 R=0")


def lean_moments():
    text = (ROOT / "formal/Cubic.lean").read_text()
    names = re.findall(r"^theorem (\w+)", text, re.M)
    require(names == ["phasePrimitives", "endpoints", "momentInputs", "moments",
                      "fromRemainder", "widthBounds", "zeroAttack"], "Lean names")
    def coefficients(name):
        line, = re.findall(r"^def " + name + r" .*? := (\[.*\])$", text, re.M)
        return strict_json(line)
    b, p, t = map(coefficients, ("bCoeffs", "twoF", "twoT"))
    def multiply(a, b):
        result = [0] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                result[i+j] += x*y
        return result
    def moment(poly):
        return sum(F(x, j+1) for j, x in enumerate(poly))
    bp = multiply(b, p)
    values = [moment(poly) for poly in (bp, multiply(bp, t), multiply(bp, p))]
    require(values == [F(1, 20), F(1, 126), F(1, 63)], "moments")
    print("Lean source only:", len(names), "theorems, moments", *values)


def tex_block(cert, rows):
    coef = cert["c2"]
    pos = cert["model"]["equal_area_offset_per_w"]
    require(all(rows["cubic", w][:2] == (pos, coef) for w in WIDTHS), "cubic moments")
    require(cert["model"]["q_ascending"] == [4, 0, -15, 10], "orientation")
    denominator = -1/F(cert["R_per_w3"][0])
    lines = ["% BEGIN computed data",
             rf"\newcommand{{\wMax}}{{{cert['model']['w'][1]}}}",
             rf"\newcommand{{\cTwo}}{{{coef}}}",
             rf"\newcommand{{\familyBounds}}{{-({abs(LO)})w^3\le R\le ({HI})w^3}}",
             rf"\newcommand{{\signedBounds}}{{-w^3/{denominator}<R<0}}",
             rf"\newcommand{{\degree}}{{{cert['degree']}}}",
             rf"\newcommand{{\majorant}}{{{cert['majorant']}}}",
             r"\newcommand{\certRows}{%"]
    for box in cert["boxes"]:
        l, d = box["w"]
        a = F(box["lower_det"][0])
        b = -F(box["upper_det"][1])
        lines.append(rf"$[{l},{d}]$ & $ {a}$ & $ {b}$\\")
    return "\n".join(lines + ["}", "% END computed data"])


def check_tex(tex, block):
    require(tex.count(block) == 1, "computed TeX data")
    for fragment in (r"\alpha=\arctan 2", r"H=a+ew",
                     r"through every real $0<w\le\wMax$.", r"\tau_b=-w/2+(\cTwo)w^2+bw^3",
                     r"=-\frac{40}{81}w^3.", r"=\frac4{27}w^3",
                     r"H=\alpha+2\Var(T)w^2+R,\qquad \familyBounds",
                     r"e=1/2,\qquad H=\alpha+(\cTwo)w^2+R,\qquad",
                     r"\signedBounds \quad(0<w\le\wMax)",
                     r"q(1-s)=4-15s^2+10s^3", r"\certRows" + "\n" + r"\bottomrule",
                     r"\frac{\majorant}{8}(d/2)^{10}",
                     r"R(1/8)=\frac{19}{200}-\arctan\!\frac{2}{21}>0"):
        require(tex.count(fragment) == 1, "paper formula " + fragment)
    for name in ("cTwo", "familyBounds", "signedBounds", "wMax", "certRows", "degree", "majorant"):
        require(not re.search(r"\\(?:renewcommand|def)\s*\{?\\" + name + r"\b", tex),
                "redefined " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", type=Path, default=TABLE)
    parser.add_argument("--certificate", type=Path, default=INTERVAL / "certificate.json")
    parser.add_argument("--paper", type=Path, default=ROOT / "paper.tex")
    parser.add_argument("--emit-tex", action="store_true", help="print only the computed block")
    args = parser.parse_args()
    raw = args.table.read_bytes().decode("ascii")
    rows = parse_table(raw)
    cert = certificate(args.certificate)
    block = tex_block(cert, rows)
    if args.emit_tex:
        require(raw == run(HERE / "check_table.py") == TABLE.read_text(), "unregistered table")
        print(block)
        return
    compare_tables(raw, rows)
    check_tex(args.paper.read_text(), block)
    print(f"shapes={len(NAMES)} widths={len(WIDTHS)}")
    print("cubic", cert["c2"], "boxes", len(cert["boxes"]), "R/w^3", *cert["R_per_w3"])
    attack()
    lean_moments()
    print("OK paper, certificate and transfer")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, ArithmeticError, KeyError, TypeError, IndexError, RecursionError) as exc:
        print("REJECT", exc, file=sys.stderr)
        sys.exit(1)
