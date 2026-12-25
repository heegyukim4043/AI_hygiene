"""Reconstruct the published assignment and selection counts."""
import csv
from pathlib import Path

from .selection import OUTCOMES, SCOPES, SELECT, check

ROOT = Path(__file__).resolve().parents[1]


def load():
    data = {}
    for table in ("selection", "roles", "stages", "retrieval", "overlap"):
        path = ROOT / "data" / (table + ".csv")
        with path.open(encoding="utf-8", newline="") as handle:
            data[table] = [{k: int(v) if v.isdecimal() else v for k, v in row.items()}
                           for row in csv.DictReader(handle)]
    return data


def analyse(data):
    selection, roles, stages, retrieval, overlap = (
        data[k] for k in ("selection", "roles", "stages", "retrieval", "overlap"))
    check([r["rule"] for r in selection] == list(SELECT), "selection rules")
    check([r["rq"] for r in roles] == ["RQ1", "RQ2", "RQ3"], "question order")
    for r in selection:
        check(r["passage"] + r["held"] == r["reports"]
              and r["rq1"] + r["rq2"] + r["rq3"] == r["pairs"], "selection counts")
    check(len(stages) == 9, "stage table")
    for i in range(0, 9, 3):
        all_reports, read, held = stages[i:i+3]
        for key in ("reports", "assignments", "direct", "any", "multiple"):
            check(all_reports[key] == read[key] + held[key], "passage split")
    for r in roles:
        check(r["focus"] == sum(r[k] for k in
              ("direct_read", "direct_held", "other_read", "other_held"))
              == selection[0][r["rq"].lower()], "RQ coverage")
        check(0 <= r["D_direct"] <= r["D"] <= r["focus"], "component coverage")
    check(sum(r["prior"] for r in roles) == stages[0]["assignments"], "initial frame")
    check(sum(r["direct_read"] for r in roles) == stages[7]["direct"]
          and sum(r["direct_held"] for r in roles) == stages[8]["direct"], "roles")
    check(stages[6]["assignments"] == selection[0]["pairs"]
          and stages[3]["reports"] == stages[6]["reports"] == selection[0]["reports"],
          "fixed membership")
    check([(r["path"], r["rule"]) for r in retrieval]
          == [(p, r) for p in SCOPES for r in OUTCOMES], "retrieval order")
    for r in retrieval:
        check(r["flagged"] == r["health_only"] + r["safety"]
              and r["total"] == r["with_rows"] + r["automatic_without_rows"],
              "retrieval counts")
    check([r["group"] for r in overlap] == ["specific", "other", "proxy", "all"],
          "cross-tab rows")
    for r in overlap:
        check(r["original"] + r["extra"] == r["widest"]
              and r["widest"] + r["no_row"] + r["no_term"] == r["total"], "overlap")
    for key, val in overlap[-1].items():
        if key != "group":
            check(sum(r[key] for r in overlap[:-1]) == val, "overlap margins")
    check(retrieval[0]["flagged"] == overlap[-1]["original"]
          and retrieval[3]["flagged"] == overlap[-1]["widest"], "retrieval margins")
    return {
        "direct_assignments": [s["direct"] for s in stages[::3]],
        "loss_outside_focus": stages[0]["direct"] - stages[3]["direct"],
        "loss_inside_focus": stages[3]["direct"] - stages[6]["direct"],
        "passage_multiple_reports": [s["multiple"] for s in stages[1::3]],
        "added_health_only": retrieval[3]["health_only"] - retrieval[0]["health_only"],
        "added_safety": retrieval[3]["safety"] - retrieval[0]["safety"],
        "scale_evidence": overlap[0],
        "eligible_reports_final": None,
        "independent_human_verification": False,
    }
