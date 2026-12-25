"""Verify a completed --all run against S23 data and optional print references."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from analysis.tables import ROOT, load, analyse
from analysis.snapshot import build, export
from analysis.selection import check
from figures.generate import NAMES
from figures.inputs import prepare
from stats.summary import run


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decoded(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify(out, exact=False):
    ref = decoded(ROOT / "reference.json")
    hashes = {p.name: digest(p) for p in (ROOT / "data").iterdir() if p.is_file()}
    check(hashes == ref["data"], "input files in data/")
    summary = decoded(out / "summary.json")
    check(summary["input_sha256"] == hashes, "input hashes at run time")
    data = load()
    for key, value in analyse(data).items():
        check(summary[key] == value, key)
    snapshot = build(data)
    stats = run(data, snapshot[2])
    check(summary["statistical_rows"] == {k: len(v) for k, v in stats.items()}, "statistics")
    # Compare parsed rows for cross-platform line endings.
    def parsed(file):
        with file.open(encoding="utf-8", newline="") as f:
            return list(csv.reader(f))

    with TemporaryDirectory() as temp:
        for name, tables in (("analysis", {**data, "measurement": snapshot[1]}), ("stats", stats)):
            export(Path(temp) / name, tables)
            for table in tables:
                key = Path(name) / (table + ".csv")
                check(parsed(Path(temp) / key) == parsed(out / key), str(key))

    from PIL import Image
    import fitz

    folder = out / "figures"
    manifest = decoded(folder / "figure_manifest.json")
    check(manifest["figure_count"] == summary["figures"]["plates"] == 10, "figure count")
    check(manifest["panels"] == summary["figures"]["panels"] == 22, "panel count")
    check(decoded(folder / "inputs.json") == prepare(data, snapshot, stats), "figure source")
    names = {"inputs.json", "panel_map.csv"} | {"panels/" + k for k in ref["panels"]}
    for name in NAMES:
        names.update([f"artwork/{name}.pdf", f"preview/{name}.png", f"overleaf/figures/{name}.png"])
    check(set(manifest["sha256"]) == names, "figure file list")
    for key, saved in manifest["sha256"].items():
        check(digest(folder / key) == saved, key)
    panels = parsed(folder / "panel_map.csv")[1:]
    check(len(panels) == 22 and {"f" + r[1] + ".pdf" for r in panels} == set(ref["panels"]),
          "panel assignments")
    for name in NAMES:
        with fitz.open(folder / "artwork" / (name + ".pdf")) as doc:
            check(len(doc) == 1 and doc[0].rect.width == 540, name)
        with Image.open(folder / "overleaf/figures" / (name + ".png")) as im:
            check(im.format == "PNG" and im.width == round(7.5 * manifest["png_dpi"]), name)
            im.verify()
    with Image.open(out / "selection.png") as im:
        im.verify()
    if exact:
        check(manifest["png_dpi"] == 1016, "exact mode needs --print --font times")
        for key, dest in (("print_png", "overleaf/figures"), ("panels", "panels")):
            for name, value in ref[key].items():
                check(digest(folder / dest / name) == value,
                      f"{name} differs from S23. Check fonts, versions and platform.")
    print("Verified inputs, six analysis tables, seven statistical tables, "
          "22 panels, ten figures and the separate diagnostic.")
    if exact:
        print("All 22 panel PDFs and ten print PNGs match the S23 reference hashes.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "build")
    parser.add_argument("--exact", action="store_true", help="Require the original print image hashes")
    args = parser.parse_args()
    verify(args.out.resolve(), args.exact)
