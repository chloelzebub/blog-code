"""Exact enumeration keeps correlation and takes peaks before summarizing."""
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
