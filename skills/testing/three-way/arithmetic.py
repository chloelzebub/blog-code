"""Independent spot checks for the ten reviews. Run with Python 3."""
from fractions import Fraction as F
from math import exp, log, ceil
from itertools import product
from statistics import mean

# 01. Withdraw, then spike vs. spike, then withdraw.
for start, removed, post, expected in [(12, 4, 14, F(14, 3)), (18, 6, 12, F(4))]:
    assert F(start, 3)==removed
    assert post + removed == 18
    assert F(post, 3) == expected

# 02. Vehicle-adjusted responses.
vehicle = [50, 49, 45, 44, 50]
def suppression(treated):
    return [a-b for a,b in zip(vehicle,treated)]
low = suppression([50,49,39,36,48])
high = suppression([50,49,33,28,46])
assert low == [0,0,6,8,2] and high == [2*x for x in low]

# 03. Counting only distinct new participants.
assert 300-75 == 225

# 04. On all independent sign pairs f(x,y) = x + xy. Swap x into B.
points = list(product([-1,1], repeat=2))
def f(x,y):
    return x + x*y
V = mean(f(*a)**2 for a in points)
rows = [(f(*a), f(*b), f(a[0],b[1])) for a,b in product(points,repeat=2)]
correct = (mean(a*(d-b) for a,b,d in rows)/V, mean((b-d)**2 for a,b,d in rows)/(2*V))
reversed_pair = (mean(b*(d-a) for a,b,d in rows)/V, mean((a-d)**2 for a,b,d in rows)/(2*V))
assert correct == (0.5,1.0) and reversed_pair == (0.0,0.5)

# 05. Missing predictions move a rank but cannot reverse this decision.
rank = ceil(240*F(95,100))
assert (rank-8,rank)==(220,228) and 218+8<rank

# 06. Use exact decay between event times and cross-check by convolution.
k = log(2)
r = transferred = 0
for duration,rate in [(1.5,2),(.5,0),(1,2),(1,0)]:
    r = r*exp(-k*duration)+rate*(1-exp(-k*duration))/k
    transferred += rate*duration
direct = 2/k*(2**(-2.5)-2**(-4)+2**(-1)-2**(-2))
assert transferred==5 and abs(r-direct)<1e-12
print("Receiver at 4 h:",r)

# 07. The two right-hand sides agree under a=gk, b=k.
for g,k,c,s in product([1,2,4],repeat=4):
    a,b,y=g*k,k,g*s
    assert g*k*(c-s)==a*c-b*y

# 08. This criterion is inclusive.
assert F(162,180)==F(90,100) and F(17,20)==F(85,100)
assert F(179,200)==F(895,1000)
assert F(16,20)<F(85,100)

# 09. For the unused column, c=a exactly, with the given moments.
assert (29-24)/5 == 1

# 10. Integer masses in hundredths keep equality at the quantile exact.
def interval(missing):
    pairs = [(3,20),(7,20),(9,25),(14,25),(missing,10)]
    values = sorted(v for v,w in pairs for _ in range(w))
    return (values[9], values[89])
for x in (0,1,2,3,7,14,15,100000):
    assert interval(x)==(min(3,x),14)
print("All numerical spot checks passed.")
