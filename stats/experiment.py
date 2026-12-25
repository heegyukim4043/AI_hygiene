"""S23 Tables S5 and S7. Only aggregate statistics enter these calculations."""
import csv
import math
from pathlib import Path

from analysis.selection import check

DATA = Path(__file__).resolve().parents[1] / "data"
SERIES = tuple((s, y) for s in ("complete31", "match27") for y in ("demand", "flow"))
ARMS = ("automatic", "fixed", "human")


def read_table(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def welch(automatic, fixed):
    """Pointwise two-sided 95% interval for automatic minus fixed, assuming independent arms."""
    from scipy.stats import t

    (a, x, s), (b, y, u) = automatic, fixed
    v, w = s * s / a, u * u / b
    check(v + w > 0, "Welch standard error")
    df = (v + w)**2 / (v**2 / (a - 1) + w**2 / (b - 1))
    se = math.sqrt(v + w)
    half = float(t.isf(0.025, df)) * se
    return dict(n_automatic=a, n_fixed=b, mean_auto=x, mean_fixed=y, difference=x-y,
                standard_error=se, df=df, lower=x-y-half, upper=x-y+half)


def omnibus(arms):
    """One-way ANOVA check on participant averages. No trial covariance is available."""
    from scipy.stats import f

    total = sum(n for n, _, _ in arms.values())
    grand = math.fsum(n * m for n, m, _ in arms.values()) / total
    within = math.fsum((n - 1) * sd**2 for n, _, sd in arms.values())
    between = math.fsum(n * (m - grand)**2 for n, m, _ in arms.values())
    df1, df2 = len(arms) - 1, total - len(arms)
    check(within > 0, "one-way residual variance")
    value = (between / df1) / (within / df2)
    return dict(n_total=total, df1=df1, df2=df2, F=value, p=float(f.sf(value, df1, df2)))


def calculate(groups):
    index = {}
    for row in groups:
        key = (row["sample"], row["outcome"], row["arm"])
        check(key not in index, "duplicate arm")
        n, mean, sd = int(row["n"]), float(row["mean"]), float(row["sd"])
        check(n > 1 and math.isfinite(mean) and math.isfinite(sd) and sd >= 0, "arm summary")
        index[key] = (n, mean, sd)
    check(set(index) == {(*key, arm) for key in SERIES for arm in ARMS}, "arm coverage")
    results = []
    for sample, outcome in SERIES:
        arms = {arm: index[sample, outcome, arm] for arm in ARMS}
        row = dict(sample=sample, outcome=outcome, n_human_outside=arms["human"][0])
        row.update(welch(arms["automatic"], arms["fixed"]))
        row.update(omnibus(arms))
        results.append(row)
    return results


def index_reference(rows):
    by_key = {(r["sample"], r["outcome"]): r for r in rows}
    check(set(by_key) == set(SERIES) and len(rows) == len(SERIES), "reference rows")
    return by_key


def compare(row, ref, keys):
    for key in keys:
        tolerance = {"p": 5.001e-5, "F": 5.1e-7}.get(key, 1.1e-6)
        check(abs(row[key] - float(ref[key])) <= tolerance, f"{row['sample']} {row['outcome']} {key}")


def check_intervals(groups, references):
    """Replay the same calculations with optional local inputs and their four reference rows."""
    values = calculate(groups)
    local = index_reference(references)
    stored = index_reference(read_table("speed_reference"))
    results = []
    for row in values:
        key = (row["sample"], row["outcome"])
        ref = stored[key]
        for expected in (local[key], ref):
            compare(row, expected, ("n_automatic", "n_fixed", "n_human_outside",
                                    "mean_auto", "mean_fixed", "difference", "df", "lower", "upper"))
        compare(row, ref, ("n_total", "df1", "df2", "F", "p"))
        source = float(ref["source_F"]) if ref["source_F"] else None
        results.append({**row, "summary_F": row["F"], "reported_F_if_restricted": source})
    return results


def run():
    groups = read_table("speed_groups")
    refs = read_table("speed_reference")
    values = check_intervals(groups, refs)
    intervals, checks = [], []
    for row in values:
        tag = "all_completers" if row["sample"] == "complete31" else "post_assignment_subset"
        header = dict(sample=row["sample"], population=tag, outcome=row["outcome"])
        intervals.append({**header, **{k: row[k] for k in
                          ("n_automatic", "n_fixed", "n_human_outside", "mean_auto", "mean_fixed",
                           "difference", "standard_error", "df", "lower", "upper")},
                          "contains_zero": row["lower"] <= 0 <= row["upper"]})
        published = row["reported_F_if_restricted"]
        checks.append({**header, **{k: row[k] for k in ("n_total", "df1", "df2", "F", "p")},
                       "rounded_F": round(row["F"], 2), "reported_F": published,
                       "rounding_match": None if published is None else round(row["F"], 2) == published})
    return intervals, checks

