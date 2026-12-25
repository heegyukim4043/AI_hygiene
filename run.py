"""Reproduce the S23 analysis, statistical tables and journal figures offline."""
import argparse
import hashlib
import json
import os
from pathlib import Path

from analysis.tables import ROOT, analyse, load
from analysis.selection import replay
from analysis.snapshot import build, export


def parse(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stats", action="store_true", help="Recompute statistics and export CSV files")
    parser.add_argument("--figures", action="store_true", help="Create all ten plates and supporting statistics")
    parser.add_argument("--all", action="store_true", help="Run the analysis, statistics, figures and diagnostic")
    parser.add_argument("--plot", action="store_true", help="Create the separate selection diagnostic")
    parser.add_argument("--print", action="store_true", dest="print_size", help="Render plates as 7620 px PNGs")
    parser.add_argument("--font", choices=("auto", "times", "portable"), default="auto",
                        help="Use Times New Roman when available, or the bundled STIX family")
    parser.add_argument("--private", type=Path, help="Optional restricted input ZIP outside this repository")
    parser.add_argument("--out", type=Path, default=ROOT / "build", help="Destination for all generated files")
    args = parser.parse_args(argv)
    if args.print_size and not (args.figures or args.all):
        parser.error("--print requires --figures or --all")
    return args


def main(argv=None):
    args = parse(argv)
    out = args.out.resolve()
    if out == ROOT or (ROOT in out.parents and not out.is_relative_to(ROOT / "build")):
        raise ValueError("Use build/ or a separate output directory outside the repository")
    if args.private and args.private.resolve().is_relative_to(ROOT):
        raise ValueError("Keep restricted input outside the repository")
    tables = load()
    results = analyse(tables)
    snapshot = build(tables)
    _, measure, values = snapshot
    results["input_sha256"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted((ROOT / "data").iterdir()) if p.suffix in {".csv", ".json"}
    }
    if args.private:
        results["private_checks"] = replay(args.private, tables)
    out.mkdir(parents=True, exist_ok=True)
    export(out / "analysis", {**tables, "measurement": measure})
    if args.stats or args.figures or args.all:
        from stats.summary import run
        stats = run(tables, values)
        export(out / "stats", stats)
        results["statistical_rows"] = {k: len(v) for k, v in stats.items()}
    if args.figures or args.all:
        from figures.generate import generate
        results["figures"] = generate(tables, snapshot, stats, out / "figures", args.font, args.print_size)
    if args.plot or args.all:
        os.environ.setdefault("MPLCONFIGDIR", str(out / "mpl-cache"))
        from figures.diagnostic import plot
        plot(tables, out)
    summary = "private-summary.json" if args.private else "summary.json"
    (out / summary).write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Direct assignments: {results['direct_assignments']}. "
          f"Extra health signals: {results['added_health_only']}. "
          f"Extra safety signals: {results['added_safety']}.")
    print(f"Results: {out / summary}")
    return results


if __name__ == "__main__":
    main()

