"""Exact enumeration keeps correlation and takes peaks before summarizing."""
from fractions import Fraction
from math import ceil
from statistics import mean, pvariance

draws = [(1, 3), (3, 1)]
assert {a + b for a, b in draws} == {4}
assert {a + b for a, _ in draws for _, b in draws} == {2, 4, 6}
assert mean(map(max, draws)) == 3
assert max(map(mean, zip(*draws))) == 2
latent = [a for a, _ in draws]
observed = [mu + e for mu in latent for e in (-1, 1)]
assert pvariance(observed) == pvariance(latent) + 1
print("Mean peak 3, peak of mean 2. Observation variance 2, latent variance 1.")

# Inverse empirical CDF, ranks starting at one. None means no finite bound
# from successful values on that side. Use exact rational probabilities.


def ranks(n, missing, probability):
    k = ceil(n * probability)
    return (k - missing if k > missing else None,
            k if k <= n - missing else None)


assert ranks(100, 3, Fraction(95, 100)) == (92, 95)
assert ranks(100, 5, Fraction(5, 100)) == (None, 5)
assert ranks(100, 6, Fraction(95, 100)) == (89, None)
assert ranks(100, 0, Fraction(1, 2)) == (50, 50)
print("Three failed solves out of 100 put the 95th percentile at successful rank 92 to 95.")

# Strict misses put endpoints inside the interval.
def misses(values, low, high):
    return sum(x < low for x in values), sum(x > high for x in values)


balanced = misses(range(100), 10, 89)
one_sided = misses(range(100), 0, 79)
assert balanced == (10, 10) and one_sided == (0, 20)
assert sum(balanced) == sum(one_sided) == 20
print("Both cover 80 of 100. Upper misses double from 10 to 20.")
