"""A transfer conserves amount. A dashed modifier changes the rate only."""
from math import isclose

v1, v2, c1, c2 = 2, 5, 6, 1
for inhibition in (0, 0.5, 1):
    transfer = 3 * c1 * (1 - inhibition)
    dc1, dc2 = -transfer / v1, transfer / v2
    assert isclose(v1 * dc1 + v2 * dc2, 0)
    if transfer:
        assert v1 * dc1 + v2 * (-dc1) != 0
for kout in (0.2, 0.4):
    kin = 30 * kout
    assert kin - 30 * kout == 0
    assert kin - 25 * kout > 0
print("Transfer, missing volume conversion and untreated baseline checked.")
