"""Reproduce the equal-area coefficient and certified transfer table (standard library)."""

from fractions import Fraction as F
from math import ceil, comb, factorial, floor

# Polynomial coefficients of q(t) in ascending order, t measured from the core.
PROFILES = {
    "constant": (F(3, 2),),
    "linear": (-1, 5),
    "cubic": (-1, 0, 15, -10),
    "quintic": (-1, 0, 0, 50, -75, 30),
    "quadratic": (-1, 0, 5),
}
WIDTHS = [F(1, n) for n in (2, 4, 16, 64, 256, 1024)]
ORDER = 36
GRID = 10**45
DECIMALS = 18


def area_and_moment(q):
    mean = sum(F(c, i + 1) for i, c in enumerate(q))
    e = (4 - mean) / 5
    weighted = sum(F(c, (i + 1) * (i + 2)) for i, c in enumerate(q))
    step_weighted = 2 - 5 * (e - e**2 / 2)
    return e, (weighted - step_weighted) * F(4, 5)


def integrated(p):
    return [F(0)] + [v / i for i, v in enumerate(p, 1)]


def transfer_coefficients(q):
    """Picard coefficients of inward (u, v=-u_x) at the core edge."""
    # q(1-s) by binomial expansion.
    qs = [(-1)**j * sum(comb(i, j) * q[i] for i in range(j, len(q)))
          for j in range(len(q))]
    u, v = [F(1)], [F(2)]
    end_u, end_v = [], []
    for n in range(ORDER + 1):
        end_u.append(sum(u))
        end_v.append(sum(v))
        if n < ORDER:
            qu = [F(0)] * (len(qs) + len(u) - 1)
            for j, c in enumerate(qs):
                for k, x in enumerate(u):
                    qu[j + k] += c * x
            u, v = integrated(v), integrated(qu)
    return end_u, end_v


def at_grid_atan(n):
    """Outward bounds for atan(n/GRID), on the same integer grid."""
    if n < 0:
        lo, hi = at_grid_atan(-n)
        return -hi, -lo
    if not (5 * n <= 3 * GRID):
        raise ValueError("atan argument beyond 3/5")
    power_lo = power_hi = n
    lo = hi = 0
    for j in range(100):
        k = 2 * j + 1
        term_lo, term_hi = power_lo // k, -(-power_hi // k)
        if j % 2:
            lo -= term_hi
            hi -= term_lo
        else:
            lo += term_lo
            hi += term_hi
        power_lo = power_lo * n**2 // GRID**2
        power_hi = -(-power_hi * n**2 // GRID**2)
    # After 100 terms the alternating tail starts positive.
    return lo, hi + (-(-power_hi // 201))


def atan_bounds(lo, hi):
    left = at_grid_atan(floor(lo * GRID))[0]
    right = at_grid_atan(ceil(hi * GRID))[1]
    return F(left, GRID), F(right, GRID)


def angle_shift(rlo, rhi):
    """Bounds for a-alpha from r=tan(a)>0."""
    if not (0 < rlo <= rhi):
        raise ValueError("invalid slope interval")
    return atan_bounds((rlo - 2) / (1 + 2 * rlo), (rhi - 2) / (1 + 2 * rhi))


def inward_angle(coeffs, w):
    u, v = [sum(c * w**n for n, c in enumerate(p)) for p in coeffs]
    # Scaled sup norm of (u,v/2), 2w<=1. Geometric majorant of Picard tail.
    tail = 2 * (2 * w)**(ORDER + 1) / factorial(ORDER + 1)
    if not (u > tail and v > 2 * tail):
        raise ValueError("Picard tail reaches zero")
    return angle_shift((v - 2 * tail) / (u + tail), (v + 2 * tail) / (u - tail))


def outward_quadratic(w):
    """Independent Taylor series in inner-origin t for two fundamental columns."""
    order = 160
    # On complex |t|<=2, |q|<=21. Radial integration gives norm <=exp(21).
    # The geometric Cauchy tails at t=1 are each <=3**21/2**order.
    robin_error = F(3**22, 2**order)
    robin = []
    for u0, v0 in [(1, 0), (0, 1)]:
        u, v = [F(u0)], [F(v0)]
        for n in range(order):
            lag = u[n - 2] if n >= 2 else 0
            u.append(w * v[n] / (n + 1))
            v.append(w * (-u[n] + 5 * lag) / (n + 1))
        robin.append(2 * sum(u) + sum(v))
    a, b = robin
    if not (min(a, b) > robin_error):
        raise ValueError("Robin tail reaches zero")
    return angle_shift((a - robin_error) / (b + robin_error),
                       (a + robin_error) / (b - robin_error))


def rounded(bounds):
    """Only print a decimal if both outward endpoints round to that decimal."""
    k, h = [round(x * 10**DECIMALS) for x in bounds]
    if not (k == h):
        raise ValueError("unresolved rounding")
    integer, decimal = divmod(abs(k), 10**DECIMALS)
    return f"{'-' if k < 0 else ''}{integer}.{decimal:0{DECIMALS}d}"


def main():
    # atan(2) = atan(1/2) + 2 atan(1/3) with both additions on the first branch.
    half = atan_bounds(F(1, 2), F(1, 2))
    third = atan_bounds(F(1, 3), F(1, 3))
    alpha = [x + 2 * y for x, y in zip(half, third)]
    print("shape", "e", "c2", "w", "H", "(H-alpha)/w^2", "R", "R/w^3", sep="\t")
    for name, q in PROFILES.items():
        e, c = area_and_moment(q)
        coeffs = transfer_coefficients(q)
        # Since atan(z) = z + O(z**3), the first two coefficients of the
        # angle shift equal those of z=(v-2u)/(u+2v).
        u, v = coeffs
        linear = (v[1] - 2*u[1]) / 5
        quadratic = (v[2] - 2*u[2] - linear*(u[1] + 2*v[1])) / 5
        if not ((linear, quadratic) == (-e, c)):
            raise ValueError("phase and moment coefficients disagree")
        for w in WIDTHS:
            da = inward_angle(coeffs, w)
            if name == "quadratic":
                other = outward_quadratic(w)
                if not (max(da[0], other[0]) <= min(da[1], other[1])):
                    raise ValueError("angle enclosures disjoint")
                if not (rounded([v + e*w + a for v, a in zip(other, alpha)]) == rounded(
                    [v + e*w + a for v, a in zip(da, alpha)])):
                    raise ValueError("rounded half-widths disagree")
            dH = [v + e*w for v in da]
            h = [a + d for a, d in zip(alpha, dH)]
            r = [v - c*w**2 for v in dH]
            if name == "cubic":
                if not (-w**3 / 32 < r[0] <= r[1] < 0):
                    raise ValueError("cubic remainder outside strict bounds")
            print(name, e, c, w, rounded(h), rounded([v / w**2 for v in dH]),
                  rounded(r), rounded([v / w**3 for v in r]), sep="\t")


if __name__ == "__main__":
    main()
