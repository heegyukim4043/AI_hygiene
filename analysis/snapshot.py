"""Reconcile shared figure inputs and tabular results without loading article-level data."""
import csv
import json
from .tables import ROOT
from .selection import check


def table(name):
    with (ROOT / "data" / (name + ".csv")).open(encoding="utf-8", newline="") as fp:
        return [{k: int(v) if v.isdecimal() else v for k, v in row.items()}
                for row in csv.DictReader(fp)]


def build(data):
    v = json.loads((ROOT / "data" / "figure_values.json").read_text(encoding="utf-8"))
    q, = table("flow")
    counts = table("measurement")
    stages, role, sel, cross = [data[k] for k in ("stages", "roles", "selection", "overlap")]
    first, fixed, last = stages[::3]
    check(q["routed"] == q["imports"] - q["dups"] - q["abstract"]
          == q["outside"] + q["clear"] + q["uncertain"], "search flow")
    check(q["assigned"] == first["reports"] == q["avail"] + q["held_ref"]
          and q["pairs"] == first["assignments"], "assignment frame")
    check(q["worklist"] == q["assigned"] + q["follow"] == q["inspect"] + q["held"]
          and q["follow"] == q["followread"] + q["held_other"]
          and q["inspect"] == q["avail"] + q["followread"], "separate register")
    check(q["avail"] == q["signals"] + q["leads"] + q["other"] == stages[1]["reports"]
          and q["focus"] == last["reports"] == fixed["reports"]
          and q["focused_pairs"] == last["assignments"], "reference populations")
    check(q["rq1"] == role[0]["prior"] and q["signals"] == cross[-1]["total"]
          and q["perceived"] == cross[0]["total"] + cross[1]["total"]
          and q["implemented"] == cross[2]["total"], "measurement frame")
    check(all(0 <= row["broad"] <= row["total"] == row["health_only"] + row["safety"]
              and 0 <= row["restricted"] <= row["total"] for row in counts), "measurement totals")
    definition, = [r for r in counts if r["scenario"] == v["PRIMARY_DEF"]]
    check(definition["total"] == cross[0]["total"] and definition["broad"] == cross[0]["widest"],
          "primary measurement definition")
    check(sum(v["outcomes"].values()) == q["signals"], "outcome totals")
    for group in ("health_only", "safety"):
        cells = v["design"][group]
        check(sum(cells[:2]) == definition[group] and len(cells) == 4, "perception breakdown")
        check(sum(cells) + (q["implemented"] if group == "safety" else 0)
              == v["outcomes"][group], "measurement pathway")
    check(sum(k for _, k in v["TECH_400"]) == first["reports"]
          and dict(v["TECH_400"])["D"] == sel[0]["D"], "technology")
    check(sum(k for _, k in v["RULE_DEPTH"]) == role[0]["focus"], "rule record coverage")
    d = v["D_RQ3"]
    check(sum(k for _, k in d["parts"]) == d["opened"]
          and d["opened"] + d["held"] == d["reports"] == role[2]["D"], "RQ3 component")
    for row in data["retrieval"]:
        check(row["health_only"] <= v["outcomes"]["health_only"]
              and row["safety"] <= v["outcomes"]["safety"]
              and row["flagged"] <= row["total"] <= q["rq3"], "retrieval counts")
    # Figure 5 is an example with two overlapping periods, measured on one clock.
    (_, a, b), (_, c, d) = v["INTERVALS"]
    check(0 <= a <= c < b <= d <= v["WINDOW_MIN"], "overlapping windows")
    m = v["CHECKS"]
    check(0 <= m["omitted"] <= m["observed"] <= m["required"], "missed checks")
    return q, counts, v


def export(folder, result):
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in result.items():
        with (folder / (name + ".csv")).open("w", newline="", encoding="utf-8") as fp:
            writer = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: format(v, ".12g") if isinstance(v, float) else v
                                 for k, v in row.items()})
