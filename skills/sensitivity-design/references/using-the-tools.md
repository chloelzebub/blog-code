# What would change the answer?

In the [example](../scripts/example.py) a fixed 12 mg bolus gives `C(4) = 12/V exp(−4 CL/V)`. With CL at 1 L/h the curve peaks at 4 L. The slope there is zero. Concentration clears 1.05 mg/L between about 2.964 and 5.582 L. If I only look near 4 L I miss both changes.

## Bring one prediction

Start in the sensitivity-design folder. Use Python 3.12 or later with NumPy. Copy the example to your own Python file. Give the outcome a name, time and units. Supply a deterministic scalar function `model(p)`, a dictionary of ranges `bounds` and an interior nominal dictionary `point`. Compute derived inputs inside the function. For the full run set `independent = True` only for independent uniform drivers. Include an optional list of `scans` as in the example. The runner executes the Python file. Only run code you trust.

```sh
python scripts/run.py scripts/example.py run-01 --n 4096 --seed 31 --plot
python scripts/run.py scripts/example.py run-02 --n 8192 --seed 45
python validation/test_tools.py
```

Each output directory must be new. Compare the two estimates and any change in rank. The optional SVG uses Matplotlib. The CSV has signed derivatives in physical units, endpoint departures, normalized Morris summaries and variance fractions. Read the JSON for the design, paired differences, paths and decision brackets. The JSON Lines file has the input and prediction of each Sobol run. Keep an independent copy of the design and the exact model version for an audit.

## Pick the calculation you need

From a Python program started in the skill folder, or with its scripts directory on the import path, try the following.

```python
import sys
sys.path.insert(0, "scripts")
import sensitivity as sa
from example import model, bounds, point

v = sa.local(model, bounds, point)["effects"]["V"]
flips = sa.scan(model, bounds, point, "V", 1.05, rule=">=")
screen = sa.morris(model, bounds, trajectories=32, seed=12)
runs = []
out = sa.sobol(model, bounds, independent=True, n=2048,
               seed=13, resamples=400, save=runs)
print(v, flips["brackets"], out["effects"], out["contrasts"])
```

- `local` uses a centered step of 0.001 times the full range, then half that. It makes 1 + 6d calls for d inputs. It stops if a centered step leaves the range. At a boundary choose a justified one-sided change separately.
- `scan` varies one input with the rest fixed. It checks the nominal point and a uniform grid (`intervals=100` by default). It bisects each change of decision to an absolute input tolerance (`tolerance=1e-8`). Choose `>=`, `>`, `<=` or `<`. The margin is prediction minus cutoff. Read the boolean for the actual call. A jump can flip the call without ever equaling the cutoff. Repeat with a finer grid. Two crossings in one grid cell or an isolated touch can go unseen.
- `morris` moves each driver once per randomized path on an even grid of at least four levels. For L levels the normalized step is L/(2(L−1)). The signed mean, mean absolute effect and sample SD are `mu`, `mu_star` and `sigma`. A path costs d + 1 calls.
- `sobol` costs n(d + 2) calls. The two base matrices use independent pseudorandom uniform draws. C takes column j from B, the rest from A. The denominator is the variance of pooled A and B outputs with divisor 2n. Subtract the pooled mean from fB in the first-order numerator to reduce sensitivity to offsets. This finite-sample estimate can differ from the uncentered formula in the skill. Keep raw values. The 95% percentile intervals resample complete matched rows, including both inputs in each total-effect contrast. They describe Monte Carlo error for the fixed model. A contrast spanning zero leaves its sign unresolved. These are individual intervals without a multiple-comparison adjustment.

## Do I have to run it again?

Suppose A and B are the original two input matrices. Each executed row has an ID, a dictionary of inputs and a scalar value. For example, `{"id":"C0:7","inputs":{"CL":1.2,"V":4,"spare":0.3},"value":0.90358}` identifies the first swap in the eighth row. A and B use IDs like `A:7` and `B:7`. Map external IDs once using the original run log. Match the output to the executed input before estimating anything.

```python
names = ["CL", "V", "spare"]
issues = sa.audit(sa.design(A, B, names), records)
if issues:
    print(issues)
else:
    result = sa.archive(A, B, names, records, independent=True, resamples=400)
```

Use a list for records if you need a second pass. Audit returns a dictionary from each suspect ID to its reasons. Provide trusted values on manifest rows to check predictions too. With inputs only, a finite output attached to the wrong ID can escape detection. Without an independent manifest or provenance, say what you could not check. Use `atol` only for a justified absolute tolerance in an audit. The archive estimator expects exact input matches.

If the saved swaps instead start from B, exchange the bases and their labels consistently. For outputs already verified and aligned by ID, call `sa.indices(fA, fB, {"CL": fC_CL, "V": fC_V}, independent=True)`. Use one vector per input. For independent random rows add `resamples=400` and a seed. Leave resampling off for exact enumeration or low-discrepancy designs. Compare independent scrambles for the latter.

Dependent physiological quantities need a joint model. If independent latent drivers generate them, their indices belong to those drivers. The code cannot tell whether independence or your ranges are reasonable. It rejects declared dependence for ordinary swaps and stops on failed evaluations, constant variance or a degenerate bootstrap replicate. Inspect the failure before restarting. A probability simulator with changing randomness needs its own noise analysis. These tools do not fit the model or establish identifiability.
