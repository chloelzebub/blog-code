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

# Each summary used to select weights exposes all contributing people.
def untouched(candidates, used_groups):
    return set(candidates).difference(*used_groups)


site_a = set(range(80))
late_split = set(range(50, 80))
site_b = set(range(70, 110))
assert not untouched(late_split, [site_a])
assert len(untouched(site_b, [site_a])) == 30
print("Selecting weights on a site summary uses the whole site. 30 new IDs remain.")

# Identical visit rates can hide opposite persistence.
first = set(range(20))
for second, twice in [(first, 20), (set(range(20, 40)), 0)]:
    assert len(first) == len(second) == 20
    assert len(first & second) == twice
    assert len(set(range(100)) - (first | second)) == 60 + twice
print("20 of 100 at each visit. Repeat responders range from 0 to 20.")
