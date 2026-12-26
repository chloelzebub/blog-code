# Modeling notes: interactive modules

Self-contained HTML + JavaScript modules for **Modeling notes** on mechanistic modeling in pharmacology and mathematical biology.

Live site: https://chloelzebub.github.io/notes/

Every module runs directly in the browser on simulated data with no build step, server, or backend required. Open any `.html` file locally or serve the folder with `python3 -m http.server`.

## Modules

### Part I · Foundations
| Module | Topic |
|---|---|
| [`m0-why-models.html`](m0-why-models.html) | Why mechanistic models |
| [`m1-wiring-bench.html`](m1-wiring-bench.html) | Wiring diagrams to ODEs |
| [`m2-flux-forms.html`](m2-flux-forms.html) | Choosing flux forms |
| [`m3-steady-states.html`](m3-steady-states.html) | Steady states and baselines |
| [`m4-pd-blocks.html`](m4-pd-blocks.html) | PD building blocks |
| [`m5-disease-cases.html`](m5-disease-cases.html) | Disease case files |

### Part II · Calibration and uncertainty
| Module | Topic |
|---|---|
| [`m6-error-models.html`](m6-error-models.html) | Data and error models |
| [`m7-mle.html`](m7-mle.html) | Maximum likelihood |
| [`m8-sampling.html`](m8-sampling.html) | Sampling parameter space |
| [`m9-bayesian.html`](m9-bayesian.html) | Bayesian estimation |
| [`m10-uncertainty.html`](m10-uncertainty.html) | Uncertainty quantification |

### Part III · Interrogation, populations, and credibility
| Module | Topic |
|---|---|
| [`m11-sensitivity.html`](m11-sensitivity.html) | Sensitivity analysis |
| [`m12-identifiability.html`](m12-identifiability.html) | Identifiability |
| [`m13-population.html`](m13-population.html) | Population (NLME) models |
| [`m14-credibility.html`](m14-credibility.html) | Model credibility |

## Try it on your model

Each module ends with a question for one of the [skills](../skills/README.md), the inputs to give it and
an answer to compare with yours. For a complete example, open [M9](m9-bayesian.html) and try the
four-chain question. To reproduce the numbers, run `python skills/mcmc-diagnostics/validation/validate_mcmc.py`
from the repository root with NumPy and SciPy installed.

## Checking the notes

Edit the modules here. From the repository root, run `python3 tools/check_notes.py` to check the sequence,
links to the skills and answer keys. Run `node tools/check_notes.cjs` for the browser checks at two
screen widths. This needs Playwright and Chromium. Set `CHROME_PATH` to use a local Chrome executable.
The browser checks block external requests, including web fonts.

With the Quarto site alongside this repository, `python3 tools/check_notes.py --site ../site` compares
the two copies. Use `python3 tools/check_notes.py --sync ../site` to overwrite the site's copies of the
15 modules, drawing engine and banner with the files here. The index stays in `site/notes/index.qmd`.
Publish any new skill files before publishing the notes that link to them.

## Shared drawing engine

[`inkcanvas.js`](inkcanvas.js) renders the light sage-white archival paper texture, hand-inked lines, stippled shadows, and Okabe–Ito color tokens shared across all 15 modules.

## Further reading

See [`REFERENCES.md`](REFERENCES.md) for the consolidated list of verified citations (with DOIs and official guidance links) shown at the bottom of each module.

## License

Code: MIT (see repository `LICENSE`). Prose and visuals: CC BY 4.0.
