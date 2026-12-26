"""Ce' = 2(C-Ce), C = dose exp(-t). Compare two dose scales."""
from math import exp, log


def trajectory(dose):
    return [(dose * exp(-i/100), 2*dose*(exp(-i/100)-exp(-2*i/100))) for i in range(1601)]


def area(points):
    return sum(x*v - y*u for (x, y), (u, v) in zip(points, points[1:] + points[:1])) / 2


for dose in (1, 5):
    curve = trajectory(dose)
    peak = max(range(len(curve)), key=lambda i: curve[i][1])
    assert abs(peak/100 - log(2)) <= 0.005
    assert area(curve) > 0
    assert area([(x, 20-y) for x, y in curve]) < 0
print("Peak time unchanged at fivefold exposure. Reversing the response reverses the loop.")

# Put the same first-order lag before or after tissue exposure.
# A measures a delayed tissue concentration, B has a downstream filter.
plasma, delayed = zip(*trajectory(1))
tissue_a, response_a = delayed, delayed
tissue_b, response_b = plasma, delayed
assert response_a == response_b
assert tissue_a[0] == 0 and tissue_b[0] == 1
assert abs(tissue_a[10] - tissue_b[10]) > 0.7
print("Identical response. Measuring tissue early separates the two idealized stories.")

# Instant damage with delayed disappearance versus delayed loss of viable tissue.
for t in (0, 1, 4):
    viable, damage = 7, 3*exp(-t)
    delayed_loss = 7 + 3*exp(-t)
    assert viable + damage == delayed_loss
    assert viable < delayed_loss
assert 7 + 3*exp(0) == 10
print("Identical total readings. A viability measurement separates the models.")
