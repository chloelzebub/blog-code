"""Replay the archived cases with NumPy 2 in a new directory."""
import argparse
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    root = parser.parse_args().destination
    source = Path(__file__).with_name("make_planted_bug_cases.py").read_text()
    root.mkdir()
    # Keep all planted errors, including the coarse trapezoid. Fail on a crashed case.
    script = root / "generate.py"
    script.write_text(source.replace("np.trapz(", "np.trapezoid(")
                      .replace("timeout=900)", "timeout=900, check=True)"))
    subprocess.run([sys.executable, script.name], cwd=root, check=True)
