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

# Fixed tank. The monitor is a separate signal with no instantaneous response.
tank, volume, monitor = 6, 2, 3
before = tank / volume, monitor
tank += 4
after = tank / volume, monitor
assert before == (3, 3) and after == (5, 3)
print("At the spike, concentration jumps from 3 to 5 mg/L. The monitor stays at 3.")

# Binding can change the reading without losing any material.
states = [(10, 0), (6, 4)]
assert [free / 2 for free, bound in states] == [5, 3]
assert [(free + bound) / 2 for free, bound in states] == [5, 5]
print("Free falls from 5 to 3 mg/L. Total stays at 5.")
