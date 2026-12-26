"""A well-spaced sample can still describe the wrong joint population."""
from random import Random

rng = Random(31)
n = 64
strata = list(range(n))
rng.shuffle(strata)
u = [(i + rng.random()) / n for i in strata]
assert sorted(int(x*n) for x in u) == list(range(n))
volumes = [10 + 20*x for x in u]
clearances = [0.2*v for v in volumes]
assert all(abs(cl/v - 0.2) < 1e-12 for cl, v in zip(clearances, volumes))
rng.shuffle(clearances)
assert any(abs(cl/v - 0.2) > 0.01 for cl, v in zip(clearances, volumes))
assert len([v for v in volumes if v < 20]) == 32
weights = [1]*32 + [0]*32
assert sum(weights)**2 / sum(w*w for w in weights) == 32
print("64 strata. Shuffling preserves the marginals and breaks the ratio. Effective size 32.")
