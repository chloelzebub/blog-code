"""Repeat Trial 1. Write a new CSV to stdout, keeping the published table intact."""
import argparse
import csv
import sys

from trial1_tgi_multiverse import TRUTH, TRUE_P, predict, run, screen, verdicts


def rows(seed):
    _, members = run(seed)
    truth = predict(TRUTH, TRUE_P)
    _, crossed = screen(members)
    for label, subset in (("all 24", None), ("screen then cross", crossed)):
        results, _ = verdicts(members, truth, only=subset)
        for row in results:
            yield {**row, "seed": seed, "loop": label}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seeds", type=int, nargs="*", default=[1, 2, 3])
    writer = None
    for seed in parser.parse_args().seeds:
        for row in rows(seed):
            if writer is None:
                writer = csv.DictWriter(sys.stdout, fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
        sys.stdout.flush()
