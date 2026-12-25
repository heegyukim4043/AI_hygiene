"""Export S23 estimates by denominator and source. Endpoints and estimands stay separate."""
from . import experiment


def descriptive(data, display):
    h, s = (display["outcomes"][k] for k in ("health_only", "safety"))
    q = []
    for r in data["roles"]:
        direct = r["direct_read"] + r["direct_held"]
        q.append(dict(rq=r["rq"], assigned=r["prior"], focused=r["focus"],
                      provisional_direct=direct, direct_accessible=r["direct_read"],
                      direct_held=r["direct_held"], D_total=r["D"], D_direct=r["D_direct"],
                      share_direct_within_D=r["D_direct"] / r["D"] if r["D"] else None))
    recovery = []
    for r in data["retrieval"]:
        recovery.append({**r, "health_denominator": h, "safety_denominator": s,
                         "signals_denominator": h + s, "health_recovered": r["health_only"]/h,
                         "safety_recovered": r["safety"]/s, "all_recovered": r["flagged"]/(h+s)})
    return q, recovery


def source_estimates(display):
    """Carry reported estimates and their 95% limits. No refitting or pooled effect."""
    odds, prevalence, burnout = [], [], []
    for k, out, measure, dataset in (("OSH_PULSE_OR", odds, "OR", "OSH Pulse 2022"),
                                     ("SWEDEN_PR", prevalence, "PR", "Swedish logistics"),
                                     ("BURNOUT_OR", burnout, "OR", "Platform labour control")):
        for i, row in enumerate(display[k]):
            label, value, low, high = row[:4]
            if not 0 < low <= value <= high:
                raise ValueError("Invalid positive ratio interval")
            model = (("function count" if i == 0 else "joint functions") if k == "OSH_PULSE_OR"
                     else ("adjusted" if row[4] else "crude") if k == "SWEDEN_PR" else label)
            out.append(dict(dataset=dataset, contrast=label, model=model, measure=measure,
                            estimate=value, lower=low, upper=high, contains_one=low <= 1 <= high))
    return odds, prevalence, burnout


def run(data, display):
    intervals, checks = experiment.run()
    role, retrieval = descriptive(data, display)
    odds, pr, burnout = source_estimates(display)
    return {"S5_welch": intervals, "S7_anova": checks, "roles": role, "recovery": retrieval,
            "reported_4A_OR": odds, "reported_4B_PR": pr, "reported_S4A_OR": burnout}

