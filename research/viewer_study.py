"""Validate counterbalanced viewer responses offline. Never promote a release."""
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys
from evaluation import interval


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def design(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    schedule = defaultdict(list)
    for row in rows:
        person, order = int(row["participant"]), int(row["order"])
        scene, mode = row["scene"], row["mode"]
        require(person > 0 and re.fullmatch(r"[A-Za-z0-9_-]{1,32}", scene), "invalid assignment")
        require(mode in ("original", "edited"), "unknown condition")
        schedule[person].append((order, scene, mode))
    require(len(schedule) >= 2, "insufficient assignments")
    scenes = {s for group in schedule.values() for _, s, _ in group}
    require(len(scenes) >= 2, "insufficient scenes")
    for group in schedule.values():
        group.sort()
        require(len(group) == len(scenes) and {s for _, s, _ in group} == scenes, "repeated or missing scene")
        require([o for o, _, _ in group] == list(range(1, len(group)+1)), "invalid order")
        require(abs(sum(1 if m == "original" else -1 for _, _, m in group)) <= 1, "arm imbalance")
    balance = Counter((s, m) for group in schedule.values() for _, s, m in group)
    require(all(abs(balance[s, "original"] - balance[s, "edited"]) <= 1 for s in scenes), "scene imbalance")
    return dict(schedule)


def responses(plan, records):
    seen, rows = set(), []
    for form in records:
        require(set(form) == {"version","participant","consent","caption_dependent","responses"}, "invalid form")
        participant = form["participant"]
        require(type(participant) is int and participant in plan and participant not in seen, "duplicate or unassigned participant")
        require(form["version"] == "NS-viewer-1" and form["consent"] is True, "consent or version")
        require(type(form["caption_dependent"]) is bool, "missing access group")
        seen.add(participant)
        answers = form["responses"]
        require(isinstance(answers, list) and len(answers) == len(plan[participant]), "incomplete session")
        for (order, scene, mode), values in zip(plan[participant], answers):
            require(set(values) == {"order","comprehension","early","comfort","distraction","preference"}, "invalid fields")
            require(all(type(v) is int for v in values.values()) and order == values["order"], "invalid sequence")
            require(all(values[k] in (0,1) for k in ("comprehension","early")), "invalid binary rating")
            require(all(1 <= values[k] <= 5 for k in ("comfort","distraction","preference")), "invalid rating")
            rows.append(dict(participant=participant, scene=scene, mode=mode,
                             caption_dependent=form["caption_dependent"], **values))
    return rows


def summarize(rows, rounds):
    persons = {r["participant"] for r in rows}
    counts = Counter((r["scene"],r["mode"]) for r in rows)
    complete = all(counts[s, m] for s, _ in counts for m in ("original", "edited"))
    out = dict(participants=len(persons), trials=len(rows), both_arms_per_scene=complete if rows else False)
    # Suppress very small groups and avoid pooling missing arms into a comparison.
    if not complete or len(persons) < 3:
        return {**out, "estimates":None}
    estimates = {}
    for field in ("comprehension","early","comfort","distraction","preference"):
        means = {m:statistics.mean(r[field] for r in rows if r["mode"]==m) for m in ("original","edited")}
        est = {**means,"difference":means["edited"]-means["original"]}
        if field in ("comprehension","early"):
            inputs = [dict(r, comprehension=r[field]) for r in rows]
            est["interval95"] = interval(inputs, rounds)
        estimates[field] = est
    return {**out, "estimates":estimates}


def evaluate(plan, forms, rounds=5000):
    require(type(rounds) is int and 100 <= rounds <= 50000, "invalid rounds")
    rows = responses(plan, forms)
    all_results = summarize(rows, rounds)
    access = summarize([r for r in rows if r["caption_dependent"]], rounds)
    # A pilot, incomplete design or non-powered study never enables a feature.
    checks = {}
    for name, group in (("all",all_results), ("caption_dependent",access)):
        est = group["estimates"]
        if not est or any(est[k]["interval95"]["valid"] < math.ceil(.95*rounds) for k in ("comprehension","early")):
            checks[name] = None
        else:
            checks[name] = dict(comprehension_lower_above_minus_5pp=est["comprehension"]["interval95"]["lower"] > -.05,
                                early_disclosure_upper_below_zero=est["early"]["interval95"]["upper"] < 0)
    return dict(assigned=len(plan), available=all_results["participants"], complete=len(plan)==all_results["participants"],
                pilot_size=12<=all_results["participants"]<=20, all=all_results, caption_dependent=access,
                orientation="edited minus original", rounds=rounds, checks=checks, promotion=False)


if __name__ == "__main__":
    try:
        plan = design(Path(sys.argv[1]))
        files = [Path(name) for name in sys.argv[2:]]
        require(all(f.stat().st_size <= 1000000 for f in files), "large input")
        data = evaluate(plan, [json.loads(f.read_bytes()) for f in files])
        print(json.dumps(data, indent=2, allow_nan=False))
    except (ValueError, TypeError, IndexError, KeyError, OSError, csv.Error, RecursionError):
        sys.exit("Study input refused. Check the schedule, consent, unique sessions, order and rating ranges.")
