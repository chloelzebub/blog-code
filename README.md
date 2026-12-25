# Modeling methods on biological problems: code

![Hand-drawn pipeline from a model switchboard through an atlas and four studies to a digital twin (synthetic data)](banner.png)

Code for a blog series in which each post takes one modeling method and applies it to one
biological question. The posts follow one thread, getting a drug into a tumor.
Blog: https://chloelzebub.github.io

| Post | Method | Question |
|---|---|---|
| [01](posts/01-pde-modes-spheroid) | modal reduction of a diffusion PDE | which molecules reach the core of a spheroid, and how many modes that takes |
| [02](posts/02-compartmental-gardening) | compartmental gardening: reducing a PBPK model (arrange, prune, mass, divide, shape, graft) | how small a body model can be and still predict the tumor response |
| [03](posts/03-mechanistic-multiverse) | mechanistic multiverse analysis (assumption switchboard) | which tumor predictions are shared by every model the data allow, and which split |

Later posts are added here as they are published. All data are simulated.

## Modeling notes

[`notes/`](notes) holds the HTML and JavaScript source for all 15 interactive modules at [chloelzebub.github.io/notes](https://chloelzebub.github.io/notes/), along with the shared [`inkcanvas.js`](notes/inkcanvas.js) drawing engine. No build step required; all data are simulated.

## Skills for AI models

[`skills/`](skills) holds instruction files an AI model can follow to apply these methods to another model.
Each says what it was tested on and where it stops. Start with [`skills/README.md`](skills/README.md).

## Setup

With [uv](https://docs.astral.sh/uv/):

    uv sync
    uv run python run.py 02          # one post: its results, then its figures
    uv run pytest posts

Or with pip: `pip install numpy scipy matplotlib pytest`, then `python run.py 02`.

Post 03 uses post 02's code for the drug input, and its fits take a few minutes on four cores.

## Layout

    posts/NN-name/code/        models, analysis scripts, tests
    posts/NN-name/code/figs/   one script per figure; each writes posts/NN-name/figures/
    posts/NN-name/results/     tables written by the analysis scripts (not tracked)
    notes/                     HTML/JS source for the 15 interactive Modeling notes modules
    skills/NAME/SKILL.md       instructions for an AI model; skills/NAME/validation/ holds the tests
    style/                     a stand-in for the figure style package used for the posts
    run.py                     reproduce a post
    tools/export.py            how this repository is filled from the working folders

Fonts: figures use Montserrat if it is installed, otherwise the matplotlib default.
Run times and the fit-timing tables depend on the machine; every other number in a post
should reproduce.

## License

Code: MIT (see LICENSE). Blog text and figures: CC BY 4.0.
