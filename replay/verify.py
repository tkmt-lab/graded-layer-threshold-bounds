"""Exact certificate for the first even mode of the specified symmetric cubic layer."""

import argparse
from copy import deepcopy
from fractions import Fraction as Q
import json
from math import ceil, floor
from pathlib import Path

INPUT = {
    "q_ascending": [4, 0, -15, 10],
    "outer_state_inward": [1, 2],
    "s_outer_to_inner": ["0", "1"],
    "w": ["0", "1/2"],
    "core_q": -1,
    "exterior_q": 4,
    "equal_area_offset_per_w": "1/2",
}
HALF = Q(1, 2)
TARGET = (Q(1, 16), Q(1, 8))
RADIUS = 2
# Absolute Taylor coefficient sum at radius 2, for either comparison function.
MAJORANT = 9 * 3**6
LOW_K, HIGH_K = -Q(1, 32), Q(0)
DEFAULT = Path(__file__).with_name("certificate.json")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, "duplicate JSON key " + k)
        obj[k] = v
    return obj


def strict_json(raw):
    def reject(value):
        raise ValueError("unexpected number " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_float=reject, parse_constant=reject)


def same_schema(value, ref):
    require(type(value) is type(ref), "certificate type")
    if isinstance(ref, dict):
        require(value.keys() == ref.keys(), "certificate keys")
        for k in ref:
            same_schema(value[k], ref[k])
    elif isinstance(ref, list):
        require(len(value) == len(ref), "certificate length")
        for x, y in zip(value, ref, strict=True):
            same_schema(x, y)
    elif isinstance(ref, str):
        require(value and len(value) <= 64, "certificate string")


def integral(p):
    return [Q(0)] + [v / n for n, v in enumerate(p, 1)]


def product(p, q, degree):
    coeff = [Q(0)] * (degree + 1)
    for i, x in enumerate(p[:degree + 1]):
        for j, y in enumerate(q[:degree + 1 - i]):
            coeff[i + j] += x * y
    return coeff


def endpoint_series(degree):
    """Picard coefficients are polynomials in s. Evaluate at the inner edge."""
    q = INPUT["q_ascending"]
    u, v = [Q(1)], [Q(2)]
    a, b = [], []
    for n in range(degree + 1):
        a.append(sum(v) - 2 * sum(u))
        b.append(sum(u) + 2 * sum(v))
        if n < degree:
            u, v = integral(v), integral(product(u, q, len(u) + len(q) - 2))
    return a, b


def angle_coefficients(a, b):
    # The direction has zero determinant with the exact endpoint.
    require(a[0] == 0 and b[0] == 5, "step endpoint")
    linear = a[1] / b[0]
    quadratic = (a[2] - b[1] * linear) / b[0]
    require(linear == -HALF and quadratic == Q(1, 10), "angle coefficients")
    return linear, quadratic


def determinant_series(a, b, linear, quadratic, cubic):
    """sin(t)'=t' cos(t), cos(t)'=-t' sin(t), differentiating in w."""
    degree = len(a) - 1
    t = [0, linear, quadratic, cubic]
    sin, cos = [Q(0)], [Q(1)]
    for n in range(1, degree + 1):
        terms = range(1, min(3, n) + 1)
        sn = sum(i * t[i] * cos[n - i] for i in terms) / n
        cn = -sum(i * t[i] * sin[n - i] for i in terms) / n
        sin.append(sn)
        cos.append(cn)
    ac, bs = product(a, cos, degree), product(b, sin, degree)
    det = [x - y for x, y in zip(ac, bs)]
    require(det[:3] == [0, 0, 0], "missing cubic zero")
    return det[3:]


def signed_range(coeff, left, right, error):
    """Horner range on one closed width interval, followed by analytic tail."""
    lo = hi = coeff[-1]
    for c in reversed(coeff[:-1]):
        corners = (left * lo, left * hi, right * lo, right * hi)
        lo, hi = c + min(corners), c + max(corners)
    return lo - error, hi + error


def prepare(degree):
    require(type(degree) is int and 3 <= degree <= 24, "degree")
    a, b = endpoint_series(degree)
    linear, quadratic = angle_coefficients(a, b)
    polynomials = [determinant_series(a, b, linear, quadratic, k)
                   for k in (LOW_K, HIGH_K)]
    return quadratic, polynomials


def enclosures(polynomials, degree, left, right):
    # |tail F| <= M (w/2)^(degree+1) before symbolic removal of w^3.
    error = Q(MAJORANT, RADIUS**3) * (right / RADIUS)**(degree - 2)
    return error, [signed_range(p, left, right, error) for p in polynomials]


def outward(bounds):
    grid = 10000
    lo, hi = bounds
    return [str(Q(floor(grid * lo), grid)), str(Q(ceil(grid * hi), grid))]


def width_summary(quadratic):
    lower = quadratic + LOW_K * HALF
    upper = quadratic  # HIGH_K = 0
    return {"target_open": list(map(str, TARGET)), "normalized": [str(lower), str(upper)],
            "target_margins": [str(lower - TARGET[0]), str(TARGET[1] - upper)]}


def worst_box(rows, field):
    # The lower comparison must be positive; the upper comparison must be negative.
    def margin(row):
        if field == "lower_det":
            return Q(row[field][0])
        return -Q(row[field][1])

    row = min(rows, key=margin)
    return {"w": row["w"], "margin": str(margin(row))}


def generate():
    degree = 12
    quadratic, polynomials = prepare(degree)
    boxes = []
    for i in range(4):
        left, right = Q(i, 8), Q(i + 1, 8)
        error, bounds = enclosures(polynomials, degree, left, right)
        boxes.append({"w": [str(left), str(right)], "tail_after_factoring": str(error),
                      "lower_det": outward(bounds[0]), "upper_det": outward(bounds[1])})
    return {"model": INPUT, "degree": degree, "c2": str(quadratic),
            "R_per_w3": [str(LOW_K), str(HIGH_K)],
            "radius": RADIUS, "majorant": MAJORANT, "boxes": boxes,
            "width_summary": width_summary(quadratic),
            "worst_det": {key: worst_box(boxes, key) for key in ("lower_det", "upper_det")}}


def verify(cert):
    require(cert["model"] == INPUT, "model mismatch")
    degree = cert["degree"]
    quadratic, polynomials = prepare(degree)
    require(Q(cert["c2"]) == quadratic, "c2 mismatch")
    require(tuple(map(Q, cert["R_per_w3"])) == (LOW_K, HIGH_K), "cubic bounds")
    require(cert["radius"] == RADIUS and cert["majorant"] == MAJORANT, "majorant")
    covered = Q(0)
    for row in cert["boxes"]:
        left, right = map(Q, row["w"])
        require(0 <= left <= covered < right <= HALF, "gap or invalid box")
        error, bounds = enclosures(polynomials, degree, left, right)
        require(Q(row["tail_after_factoring"]) == error, "tail mismatch")
        for name, (lo, hi) in zip(("lower_det", "upper_det"), bounds):
            claim_lo, claim_hi = map(Q, row[name])
            require(claim_lo <= lo <= hi <= claim_hi, "false determinant enclosure")
        low = Q(row["lower_det"][0])
        high = -Q(row["upper_det"][1])
        require(low > 0 and high > 0, "nonpositive determinant margin")
        covered = right
    require(covered == HALF, "missing endpoint")
    summary = width_summary(quadratic)
    require(cert["width_summary"] == summary, "width summary mismatch")
    lower, upper = map(Q, summary["normalized"])
    require(TARGET[0] < lower <= upper < TARGET[1], "normalized width margin")
    print(f"coefficient c2={quadratic}")
    print(f"width cover [0,{covered}], {len(cert['boxes'])} closed boxes; "
          f"{LOW_K} < R/w^3 < {HIGH_K} for positive widths")
    print(f"normalized enclosure [{lower},{upper}], "
          f"margins {lower - TARGET[0]}, {TARGET[1] - upper}")
    for field in ("lower_det", "upper_det"):
        worst = worst_box(cert["boxes"], field)
        require(cert["worst_det"][field] == worst, "worst box mismatch")
        left, right = worst["w"]
        print(f"{field} margin {worst['margin']} on [{left},{right}]")


def attack(cert):
    cases = []
    hole = deepcopy(cert)
    del hole["boxes"][1]
    cases.append(("delete interior box", hole, "gap or invalid box"))
    endpoint = deepcopy(cert)
    endpoint["boxes"][-1]["lower_det"][0] = "0"
    cases.append(("zero lower margin in endpoint box", endpoint, "nonpositive determinant margin"))
    for name, altered, expected in cases:
        try:
            verify(altered)
        except ValueError as exc:
            require(str(exc) == expected, f"{name}: unexpected rejection ({exc})")
            print(f"REJECT {name}: {exc}")
        else:
            raise ValueError(f"accepted attack: {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, default=DEFAULT)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--emit", action="store_true", help="write generated JSON to stdout")
    mode.add_argument("--attack", action="store_true", help="exercise two invalid certificates")
    args = parser.parse_args()
    if args.emit:
        print(json.dumps(generate(), indent=2))
    else:
        try:
            certificate = strict_json(args.file.read_bytes().decode("utf-8"))
            expected = generate()
            same_schema(certificate, expected)
            require(certificate == expected, "certificate differs from exact regeneration")
            verify(certificate)
            if args.attack:
                attack(certificate)
        except (OSError, RecursionError, ValueError, KeyError, TypeError, IndexError, ZeroDivisionError) as exc:
            parser.exit(1, f"REJECT: {exc}\n")
