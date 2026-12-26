"""An ideal 12 mg bolus, two independent ranges and an unused control."""
from math import exp

outcome = "Concentration at 4 h (mg/L)"
bounds = {"CL": (0.4, 2.0), "V": (2., 8.), "spare": (0., 1.)}
point = {"CL": 1., "V": 4., "spare": .5}
independent = True
scans = [dict(name="V",cutoff=1.05,rule=">=")]


def model(p):
    return 12/p["V"] * exp(-4*p["CL"]/p["V"])
