"""Week 1 baseline: fit the rate rule on attack-free driving, score every attack capture.

usage: python scripts/baseline.py <folder containing the dataset>
"""

import argparse
import sys
import time

import canids


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", help="folder that contains the capture files (searched recursively)")
    ap.add_argument("--slack", type=float, default=0.5)
    args = ap.parse_args()

    raw = canids.find_raw_dir(args.root)
    names = canids.available(raw)
    if "normal" not in names:
        print("normal_run_data.txt not found: the rule learns from attack-free driving", file=sys.stderr)
        return 1

    start = time.perf_counter()
    rule = canids.RateRule(slack=args.slack).fit(canids.add_features(canids.load(raw, "normal")))
    print(f"learned {len(rule.known_ids)} CAN IDs from normal driving")

    rows = {}
    for name in names:
        if name == "normal":
            continue
        df = canids.add_features(canids.load(raw, name))
        rows[name] = canids.scores(df["attack"], rule.predict(df))
    print(canids.table(rows).to_string())
    print(f"done in {time.perf_counter() - start:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
