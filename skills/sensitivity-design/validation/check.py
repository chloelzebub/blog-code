"""Enumerate A x B exactly for f(x,y,z) = x + xy on independent signs."""
from itertools import product
from statistics import mean

points = list(product((-1, 1), repeat=3))


def f(p):
    x, y, _ = p
    return x + x*y


variance = mean(f(p)**2 for p in points) - mean(map(f, points))**2
for j, expected in enumerate(((0.5, 1), (0, 0.5), (0, 0))):
    pairs = [(f(a), f(b), f(a[:j] + (b[j],) + a[j+1:])) for a, b in product(points, repeat=2)]
    first = mean(b*(c-a) for a, b, c in pairs) / variance
    total = mean((a-c)**2 for a, b, c in pairs) / (2*variance)
    assert (first, total) == expected
    print(j, first, total)
