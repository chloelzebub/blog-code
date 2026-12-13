"""Reproduce one post's results and figures:  python run.py 02   (or the full folder name; "all" for every post).

Figures use Chloe's figstyle package when it is installed (FIGSTYLE_PATH, or ~/tools/figstyle/python);
otherwise the stand-in in style/ is used, which keeps the same calls and a close look.
"""
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "tools"))
from export import POSTS  # noqa: E402


def run(name):
    post = REPO / "posts" / name
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(filter(None, [env.get("PYTHONPATH"), str(REPO / "style")]))
    env.setdefault("MPLBACKEND", "Agg")
    for step in POSTS[name]["steps"]:
        print(f"[{name}] {step}", flush=True)
        subprocess.run([sys.executable, str(post / "code" / step)], cwd=post / "code" / Path(step).parent,
                       env=env, check=True)
    for fig in sorted((post / "code" / "figs").glob("fig*.py")):
        print(f"[{name}] figs/{fig.name}", flush=True)
        subprocess.run([sys.executable, str(fig)], cwd=fig.parent, env=env, check=True)


if __name__ == "__main__":
    want = sys.argv[1:] or ["all"]
    names = list(POSTS) if "all" in want else [n for n in POSTS if n.startswith(tuple(want))]
    if not names:
        sys.exit(f"no post matches {want}; choose from {list(POSTS)}")
    for n in names:
        run(n)
