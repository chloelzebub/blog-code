# Would a second answer fit?

From the skill folder, use Python 3.12 or later, NumPy and SciPy. Add Matplotlib for the optional SVG. Choose a fresh directory.

```sh
python scripts/identifiability.py example --plot
python validation/test_geometry.py
```

The demonstration measures `(a−3)²` and `a+b`. The observations are 4 and 6, with SDs 1 and 2. Compare (1,5) with (5,1). The local matrix has two independent columns at either solution. The profile still splits. The JSON includes the refitted parameter vectors at the grid points. Infinite gamma is written as the string `inf`. The index in each CSV filename is its order in the supplied curve list, starting at zero.

With scripts on the Python import path, supply a deterministic vector prediction, known positive SDs and a scalar loss. For example, with independent normal errors and fixed SDs, use the sum of squared standardized residuals.

```python
import numpy as np
import identifiability as ia
def predict(p):
    return np.array([(p[0]-3)**2, p[0]+p[1]])
sd = np.array([1., 2.])
local = ia.geometry(predict, [1,5], sd, subsets=True)
def loss(p):
    return np.sum(((predict(p)-[4,6])/sd)**2)
curve = ia.profile(loss, [(0,6),(0,7)], 0, np.linspace(0,6,81), delta=3.84)
print(local["matrix"], local["rank"], local["gamma"], curve["intervals"])
ia.report(local, [curve], "fit", plot=True)
```

For local derivatives use strictly positive parameters. The code steps on the log scale, halves the step, extrapolates and divides each output row by its SD. Check the maximum step difference. The SVD uses columns normalized to unit length after weighting. The default absolute zero-column tolerance is 1e−9 and the relative rank tolerance is 1e−7. Zero columns remain visible and a deficient full system has infinite gamma. Pass a list of index tuples for selected subsets. The local check does not perform symbolic algebra.

For a profile give a finite box, a zero-based index, an increasing grid and a threshold on the **minus twice log likelihood** scale. Each point refits all other parameters. The box is rescaled for bounded multi-start optimization. Change `starts` and `seed` to check stability. Inspect failed starts. Grid values are differences from the best fit. Each interval has a pair of clipping flags. A clipped end means the scan stopped while still within the threshold. Refine the grid, extend a short scan within defensible limits and check changes in the fit. A missed narrow well, unresolved gap or failed optimization can change the answer. Under irregular likelihoods the usual 3.84 reference need not give 95% coverage.
