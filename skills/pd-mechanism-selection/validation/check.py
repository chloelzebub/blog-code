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
