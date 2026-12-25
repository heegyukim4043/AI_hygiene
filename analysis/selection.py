"""Reconstruct S23 tables from locally held flags, without extracting the input ZIP."""
import csv
import io
import zipfile
from collections import Counter, defaultdict

SELECT = ("v4", "no_D_bypass", "equal_routes", "equal_routes_no_prior12")
OUTCOMES = ("original", "health", "health_ee", "any")
SCOPES = ("title_or_field", "field_only")


def check(condition, context):
    if not condition:
        raise ValueError(f"Reproduction mismatch: {context}")


def choose(row, index):
    """Replay historical conditions, including earlier assignment holds."""
    if row["held"] == "1":
        return False
    if index == 0 and row["technology"] == "D":
        return True
    conventional = row["technology"] == "C"
    unrestricted = index >= 2
    role = index == 3 or row["direct_carry"] == "1"
    if row["RQ"] == "RQ1":
        return role and any(
            row["same_row_" + key] == "1"
            and (unrestricted or conventional == (key == "1C"))
            for key in ("1C", "1T", "1W")
        )
    if row["RQ"] == "RQ2":
        measurement = (role or row["dev"] == "1") and all(
            row[key] == "1" for key in ("used", "q2m", "q2p")
        )
        return measurement or (row["q2c"] == "1" and (conventional or unrestricted))
    check(row["RQ"] == "RQ3", "question code")
    return row["same_obs_3M_3O_eligible"] == "1" or (
        row["tlx"] == "1" and (conventional or unrestricted)
    )


def eligible(event, scope, level):
    management = event["field_hit"] == "1" or (
        scope == "title_or_field" and event["title_hit"] == "1"
    )
    return management and (
        event["safety_domain_and_word"] == "1"
        or (level >= 1 and event["health_domain"] == "1")
        or (level >= 2 and event["emotional_exhaustion"] == "1")
        or level == 3
    )


def equal(expected, **calculated):
    check(expected == calculated, "aggregate table")


def replay(path, data):
    """Read only six fixed CSV entries and return exclusively summary diagnostics."""
    from stats.experiment import check_intervals
    with zipfile.ZipFile(path) as z:
        def read(name):
            entry = z.getinfo(name + ".csv")
            check(entry.file_size < 1_000_000, "input size")
            return list(csv.DictReader(io.StringIO(z.read(entry).decode("utf-8-sig"))))

        reports = read("register")
        pairs = read("assignments")
        trace = read("trace")
        events = read("events")
        groups = read("groups")
        intervals = read("welch")
    reg = {r["report"]: r for r in reports}
    check(len(reports) == len(reg) == 400, "register")
    check(len(pairs) == len({(x["report"], x["RQ"]) for x in pairs}) == 669, "pairs")
    check({x["report"] for x in pairs} == set(reg), "assignment keys")
    check(all(x["technology"] == reg[x["report"]]["tech"] for x in pairs), "technology")
    available = {k for k, r in reg.items() if r["access"] == "passage"}
    for level, rule in enumerate(SELECT):
        keep = []
        for x in pairs:
            chosen = choose(x, level)
            check(x[rule] == str(int(chosen)), "stored assignment flag")
            if chosen:
                keep.append(x)
        ids = {x["report"] for x in keep}
        component = {k for k in ids if reg[k]["tech"] == "D"}
        count = Counter(x["RQ"].lower() for x in keep)
        equal(data["selection"][level], rule=rule, reports=len(ids), pairs=len(keep),
              D=len(component), passage=len(ids & available), held=len(ids - available),
              D_passage=len(component & available), **count,
              direct_RQ3_passage=sum(
                  x["RQ"] == "RQ3" and x["report"] in available and x["direct_carry"] == "1"
                  for x in keep))
        if level == 0:
            focus, retained = ids, keep
    restricted = [x for x in pairs if x["report"] in focus]
    for j, rows in enumerate((pairs, restricted, retained)):
        for i, keys in enumerate((set(reg), available, set(reg) - available)):
            subset = [x for x in rows if x["report"] in keys]
            direct = Counter(x["report"] for x in subset if x["direct_carry"] == "1")
            ref = data["stages"][3*j + i]
            equal(ref, stage=ref["stage"], access=ref["access"],
                  reports=len({x["report"] for x in subset}), assignments=len(subset),
                  direct=sum(direct.values()), any=len(direct),
                  multiple=sum(v > 1 for v in direct.values()))
    for ref in data["roles"]:
        rq = ref["rq"]
        subset = [x for x in retained if x["RQ"] == rq]
        cells = Counter((x["direct_carry"], x["report"] in available) for x in subset)
        d = [x for x in subset if x["technology"] == "D"]
        equal(ref, rq=rq, prior=sum(x["RQ"] == rq for x in pairs), focus=len(subset),
              direct_read=cells["1", True], direct_held=cells["1", False],
              other_read=cells["0", True], other_held=cells["0", False],
              D=len(d), D_direct=sum(x["direct_carry"] == "1" for x in d))

    q3 = {x["report"]: x for x in pairs if x["RQ"] == "RQ3" and x["report"] in available}
    tr = {x["report"]: x for x in trace}
    signals = {k for k, x in reg.items() if x["signal"]}
    check(len(trace) == len(tr) == 229 and signals <= set(tr) == set(q3), "RQ3 frame")
    obs = defaultdict(list)
    for event in events:
        obs[event["report"]].append(event)
    check(len(events) == 377 and len(obs) == 32 and set(obs) <= set(tr), "observation rows")
    fixed = {k for k, x in q3.items() if x["technology"] == "D"
             or (x["technology"] == "C" and x["tlx"] == "1")}
    check(fixed == {k for k, x in tr.items() if x["fixed_route"]}
          and not fixed.intersection(obs), "automatic routes")
    for k, x in tr.items():
        check(len(obs.get(k, [])) == int(x["archived_rows"]), "record count")
    for i, scope in enumerate(SCOPES):
        for j, rule in enumerate(OUTCOMES):
            selected = fixed | {k for k, rows in obs.items()
                                if any(eligible(ev, scope, j) for ev in rows)}
            check(all(x[scope + "_" + rule] == str(int(k in selected))
                      for k, x in tr.items()), "RQ3 stored membership")
            hit = selected & signals
            equal(data["retrieval"][4*i+j], path=scope, rule=rule,
                  with_rows=len(selected - fixed), automatic_without_rows=len(fixed),
                  total=len(selected), flagged=len(hit),
                  health_only=sum(reg[k]["signal"] == "health_only" for k in hit),
                  safety=sum(reg[k]["signal"] == "safety" for k in hit),
                  model_set=sum(reg[k]["model"] == "1" for k in selected),
                  flagged_no_wellbeing=sum(reg[k]["modified"] != "1" for k in hit))
            if i == 0 and j == 0:
                initial = hit
                check(selected == {x["report"] for x in retained
                                   if x["RQ"] == "RQ3"} & available, "two routes")
            if i == 0 and j == 3:
                widest = hit
    check(initial <= widest and all(reg[k]["signal"] == "health_only"
                                   for k in widest - initial), "additional signals")
    specific = {k for k in signals if reg[k]["scale"] == "1"}
    proxy = {k for k in signals if reg[k]["path"] == "I"}
    check(proxy == {k for k in signals if not reg[k]["scale"]}, "scale applicability")
    sets = {"specific": specific, "other": signals - specific - proxy,
            "proxy": proxy, "all": signals}
    for ref in data["overlap"]:
        keys = sets[ref["group"]]
        missing = keys - widest
        equal(ref, group=ref["group"], total=len(keys), original=len(keys & initial),
              extra=len(keys & (widest - initial)), widest=len(keys & widest),
              no_row=len(missing - set(obs)), no_term=len(missing & set(obs)))
    return {"assignment_checks": len(SELECT) * len(pairs),
            "retrieval_checks": len(SCOPES) * len(OUTCOMES) * len(tr),
            "archived_rows": len(events), "reports_with_rows": len(obs),
            "welch": check_intervals(groups, intervals)}
