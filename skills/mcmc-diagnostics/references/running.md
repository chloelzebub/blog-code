# Same center, different spread

From the skill folder, use Python 3.12 or later, NumPy and SciPy. The optional SVG needs Matplotlib. Use a new directory each time.

```sh
python scripts/chains.py example --plot
python scripts/chains.py fit --csv draws.csv --plot
python validation/test_chains.py
```

The first command runs a synthetic example. The second expects a header such as `chain,draw,clearance,volume`. Use integer draw numbers and the same retained draw IDs in each chain. Remove warmup first. The loader sorts by draw and rejects duplicates. Keep the original order within each chain. The CSV and JSON give one row or entry per scalar. The plot compares traces and rank histograms.

With scripts on the Python import path, try this on arrays in **chain by retained draw** order.

```python
import chains
columns = chains.load_csv("draws.csv")
columns["rate"] = columns["clearance"] / columns["volume"]
screen = chains.diagnose(columns["rate"], prior_sd=0.25)
print(screen["rhat"], screen["bulk_ess"], screen["tail_ess"], screen["issues"])
chains.report(columns, "checks", priors={"rate": 0.25}, plot=True)
```

Use a prior SD on the same scale. Contraction uses the sample variance of all retained draws. For odd lengths the split statistics omit the middle draw. The chain halves share a pooled rank transform with average ranks for ties. Check the larger of the ordinary and folded rank statistics. ESS uses FFT autocovariances with divisor n, between-chain variation and the initial positive, monotone sequence of paired autocorrelations. Bulk uses rank scores. Tail uses the smaller ESS of indicators at the pooled 5th and 95th percentiles. Different lag truncations can give slightly different results. ESS can exceed the draw count for negatively correlated samples.

The defaults hold a summary for fewer than four chains, a constant chain, missing diagnostics, R-hat above 1.01, either ESS below 400 or recorded divergences or depth hits. Provide retained counts via `divergences`, `depth_hits` or `accepted` as appropriate. Missing counts stay unassessed. Acceptance is reported separately. Check the sampler, prior sensitivity and precision at the requested endpoints before reporting intervals. A clear screen cannot rule out an unexplored mode.

See [Stan's posterior analysis manual](https://mc-stan.org/docs/reference-manual/analysis.html) for the statistical background.
