"""Prepare panel inputs from the same validated counts used by the analysis."""
from analysis.selection import SCOPES, check


def prepare(data, snapshot, stats):
    q, counts, source = snapshot
    v = dict(source)
    all_signals = data["overlap"][-1]
    v["RECORD_FLOW"] = [
        ["Imported rows", q["imports"]], ["After deduplication", q["imports"] - q["dups"]],
        ["After abstract rule", q["routed"]], ["Outside priority", q["outside"]],
        ["Uncertain", q["uncertain"]], ["Clear candidates", q["clear"]]]
    v["PASSAGE"] = {"Assigned reports": [q["avail"], q["assigned"]],
                    "Follow-up reports": [q["followread"], q["follow"]]}
    v["ROLES"] = {r["rq"]: [r[x] for x in ("direct_read", "direct_held", "other_read", "other_held")]
                  for r in data["roles"]}
    labels = ["Original", "No bypass", "Equal routes", "Relax prior roles"]
    v["RULES"] = [[label, r["reports"], r["D"], r["passage"]]
                  for label, r in zip(labels, data["selection"])]
    v["DEFINITIONS"] = [[r[k] for k in ("display", "scenario", "total", "health_only", "safety")]
                        for r in counts]
    specific = data["overlap"][0]["total"]
    v["BY_EXPOSURE"] = [["Perceived", specific, q["perceived"]], ["Implemented", None, q["implemented"]]]
    v["EXPERIMENT"] = stats["S5_welch"]
    v["SIGNALS_27"], v["FRAME229"] = q["signals"], q["rq3"]
    v["MISSED"] = {"missed": q["signals"] - all_signals["original"],
                   "recovered": all_signals["extra"], "no_rows": all_signals["no_row"],
                   "term": all_signals["no_term"]}
    names = ["Original", "Health", "Add emotional\nexhaustion", "Any outcome"]
    v["RETRIEVAL"] = {}
    for scope in SCOPES:
        rows = [r for r in stats["recovery"] if r["path"] == scope]
        check(len(rows) == len(names), "retrieval display")
        v["RETRIEVAL"][scope] = [[label, r["health_only"], r["safety"]]
                                 for label, r in zip(names, rows)]
    v["access"] = data["stages"]
    v["selected"] = data["selection"][0]
    v["rules"] = {r["rule"]: r for r in data["retrieval"] if r["path"] == SCOPES[0]}
    v["scale_n"] = specific
    return dict(values=v, flow=q, overlap=data["overlap"])

