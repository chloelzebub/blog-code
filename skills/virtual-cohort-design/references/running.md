# Who was still there at the second visit?

Run the example from the skill directory with Python 3.12 or later, NumPy and SciPy. Add Matplotlib for an SVG. Give each run a new directory.

```sh
python scripts/cohort.py first --n 1024 --method lhs --seed 47 --plot
python scripts/cohort.py second --n 4096 --method sobol --seed 83
python validation/test_cohort.py
```

The demonstration draws clearance and volume together, computes the elimination rate for each ID and follows an ideal concentration after a 12 mg bolus. The target population gives 75% of its weight to clearances at or above 1 L/h. Inspect subjects.csv, summary.json and the optional plot. Changing the group mix changes the distribution. There is no measurement error in this demonstration.

With scripts on the Python import path, use your own inputs and measured histories.

```python
import cohort
x = cohort.draw(4096, [1,5], [.38,.25], [[1,.7],[.7,1]], 47, method="halton")
rate = x[:,0] / x[:,1]
print(cohort.describe(x))
rows = [("A","west",t,y) for t,y in [(0,20),(4,13),(8,8)]]
rows += [("B","east",t,y) for t,y in [(0,12),(4,11),(8,8)]]
out = cohort.evaluate(rows, {"west":.7,"east":.3}, visits=[0,4,8], ratios=[.7,.45])
print(out["all_hits"], out["no_hits"], out["ess"], out["reasons"])
```

Supply positive medians, natural-log SDs and a correlation matrix **of the logs**. Exact linear dependence is allowed. Tiny negative eigenvalues within 1e−12 of zero are treated as roundoff. Methods are random, lhs, halton and sobol. Sobol uses powers of two. Stratification applies to the starting probabilities. Check the transformed sample again. Compare independent randomizations. For a different joint law, supply a scientifically justified generator and use the history checks separately.

Each row is (ID, group, visit, observed value). Supply exactly the visits of interest with baseline first. One ratio per follow-up defines a threshold relative to that person's baseline. Use `inclusive=False` for a strict comparison. Missing visits, nonfinite values and nonpositive baselines exclude the whole history. Use one consistent ID type. Conflicting groups, duplicates, unknown groups and unsupported positive target shares are errors. Supply explicit zero shares for groups present but outside the target.

A group's target share is divided among its eligible IDs. Group counts are unweighted. The overall event fractions, weight effective size and 90th percentile of the final measurement use the normalized weights. The quantile is the left inverse of the empirical CDF. No interpolation between people. For repeated Monte Carlo sampling, assess error on whole subject histories. An ID missing from every row is invisible. Compare against the original enrollment roster and record failures separately.
