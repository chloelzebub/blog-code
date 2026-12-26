"""Small reproducible checks for the five sensitivity questions."""
from math import sqrt
from statistics import mean, stdev
from itertools import product

# 01. Only y comes from B.
a, b = (1, 2, 3, 4), (5, 6, 7, 8)
assert a[:1] + b[1:2] + a[2:] == (1, 6, 3, 4)

# 02. D starts from B and takes x from A. Pick independent signs and
# component variances 12 for x, 53 for y and 35 for their interaction.
def model(x, y):
    return sqrt(12)*x + sqrt(53)*y + sqrt(35)*x*y


rows = [(model(x, y), model(u, v), model(x, v))
        for x, y, u, v in product([-1, 1], repeat=4)]
def effects(rows):
    return (round(mean(a*(d-b) for a, b, d in rows)/100, 8),
            round(mean((b-d)**2 for a, b, d in rows)/200, 8))


assert effects(rows) == (0.12, 0.47)
assert effects([(b, a, d) for a, b, d in rows]) == (0.53, 0.88)

# 03. One observation per independent scramble.
gaps = [.14, -.10, .02, .02]
assert round(mean(gaps), 4) == .02
assert round(stdev(gaps)/sqrt(len(gaps)), 4) == .049

# 04. Run IDs recover a permutation, provided the mapping can be verified.
expected = {17: a, 21: b}
saved = [(21, b), (17, a)]
assert [x for _, x in saved] != list(expected.values())
assert all(expected[i] == x for i, x in saved)

# 05. Account for covariance when comparing two estimated effects.
se = sqrt(2*.04**2*(1-.98))
assert round(se, 5) == .008
assert .40-.36-1.96*se > .01
print("All five spot checks passed.")
