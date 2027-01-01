"""N04 development diagnostic. A script-availability proxy, never a viewer probability.

Run from the Git root. Inference accepts only an already observed prefix and
its preceding dialogue. The script boundaries belong to the evaluator.
"""
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
STOP = set("a an the of for at in on it inside was is he she they we my our her his very".split())


def features(prior, visible, variant):
    def words(s):
        return re.findall(r"[a-z']+", s.casefold())

    context, seen = words(prior), words(visible)
    question = bool(context and context[0] in ("who", "where", "what", "why", "how"))
    content = [t for t in seen if t not in STOP]
    novelty = [t for t in content if t not in context]
    prefix = (min(5, len(seen)), min(3, len(content)), min(3, len(novelty)),
              bool(seen and seen[-1] in STOP), bool(set(content) & set(context)))
    if variant == "prior":
        return (1, question)
    if variant == "length":
        return (1, question, len(seen))
    if variant == "prefix":
        return (1, question, *prefix, *(x * question for x in prefix))
    raise ValueError("unknown variant")


def sigmoid(z):
    return 1 / (1 + math.exp(-max(-30, min(30, z))))


def score(weights, xs):
    return sigmoid(sum(x*w for x, w in zip(xs, weights, strict=True)))


def fit(train, variant):
    samples = []
    for r in train:
        for i in range(len(r["tokens"])+1):
            x = features(r["prior"], " ".join(r["tokens"][:i]), variant)
            # The answer is already present in the ordinary context. For
            # staged reveals only the completed phrase is labeled available.
            y = int(r["known"] or i == len(r["tokens"]))
            samples.append((x, y))
    weights = [0.0] * len(samples[0][0])
    for _ in range(240):
        grad = [0.0] * len(weights)
        for x, y in samples:
            err = score(weights, x) - y
            for j, item in enumerate(x):
                grad[j] += err * item
        weights = [w - .25*(g/len(samples) + (.01*w if j else 0))
                   for j, (w, g) in enumerate(zip(weights, grad))]
    return weights


def trace(weights, variant, prior, words):
    out = []
    prefix = []
    for word in ["", *words]:
        if word:
            prefix.append(word)
        out.append(score(weights, features(prior, " ".join(prefix), variant)))
    return out


def measure(rows, weights, variant):
    for r in rows:
        start = r["start"]
        probs = trace(weights, variant, r["prior"], r["tokens"])
        # No answer, future punctuation, onset, duration or script labels at inference.
        assert trace(weights, variant, r["prior"], r["tokens"][:start]+["unrelated", "ending"])[:start+1] == probs[:start+1]
        yield dict(id=r["id"], group=r["group"], before=probs[start], after=probs[-1],
                   delta=probs[-1]-probs[start], scripted_reveal=not r["known"],
                   prefix_scores=probs, listener_probability=None, timing="keep_source")


def choose(validation):
    # A deliberately small fixed grid, fit on the validation groups alone.
    best = None
    for cap in (.15, .3, .45, .6, .75):
        for gap in (.1, .2, .3, .4, .5, .6):
            chosen = [r for r in validation if r["before"] <= cap and r["delta"] >= gap]
            hits = sum(r["scripted_reveal"] for r in chosen)
            rank = (hits-3*(len(chosen)-hits), hits, gap, -cap)
            if best is None or rank > best[0]:
                best = rank, cap, gap
    return best[1:] if best[0][0] > 0 else None


def load():
    rows = []
    targets = json.loads((ROOT/'evidence/script-targets.json').read_bytes())
    queue = {r["id"]: r for r in map(json.loads, (ROOT/'research/review30-queue.jsonl').read_bytes().splitlines())}
    sources = {(r["group"], r["script_intent"]): k for k, r in targets.items()}
    with (ROOT/'research/review30.tsv').open(encoding='utf8') as f:
        for s in csv.DictReader(f, delimiter='\t'):
            key = sources[s["group"], s["intent"]]
            q = queue[key]
            if q["processing"] is not True or q["language"] != "en" or q["prior_dialogue"] != s["prior"]:
                raise ValueError("unapproved or mismatched input")
            if q["text"] != s["setup"]+" "+s["answer"]:
                raise ValueError("changed script")
            rows.append(dict(id=key, group=s["group"], prior=s["prior"], tokens=q["text"].split(),
                             start=len(s["setup"].split()), known=s["intent"] == "ordinary"))
    assert len(rows) == len({r["id"] for r in rows}) == 30
    assert set(Counter(r["group"] for r in rows).values()) == {2}
    return rows


def evaluate(rows, variant):
    groups = sorted({r["group"] for r in rows})
    from challenge import controls, pairs
    records = []
    stress = []
    for fold in range(5):
        tests, validation = set(groups[fold::5]), set(groups[(fold+1)%5::5])
        train = set(groups)-tests-validation
        assert len(train) == 9 and len(validation) == len(tests) == 3
        def subset(group):
            return [r for r in rows if r["group"] in group]
        assert not {tuple(r["tokens"]) for r in subset(tests)} & {tuple(r["tokens"]) for r in subset(train|validation)}
        weights = fit(subset(train), variant)
        thresholds = choose(list(measure(subset(validation), weights, variant)))
        # Freeze validation limits before seeing the separate stress set.
        # Same answer window in each model. No control feedback to fitting.
        trials = [(q, a, count, True) for _, q, a, count in pairs]
        trials += [(q, a, 2, False) for q, a in controls]
        for j, (question, reply, boundary, positive) in enumerate(trials):
            scores = trace(weights, variant, question, reply.split())
            start, end = scores[boundary], scores[-1]
            selected = thresholds is not None and start <= thresholds[0] and end-start >= thresholds[1]
            stress.append(dict(id=j, fold=fold, positive=positive, before=start, after=end, review=selected))
        for r in measure(subset(tests), weights, variant):
            selected = thresholds is not None and r["before"] <= thresholds[0] and r["delta"] >= thresholds[1]
            records.append(dict(**r, fold=fold, validation_limits=thresholds, review=selected))
    assert len(records) == len({r["id"] for r in records}) == 30
    metrics = dict(hits=sum(r["review"] and r["scripted_reveal"] for r in records),
                   false_alerts=sum(r["review"] and not r["scripted_reveal"] for r in records),
                   abstaining_folds=len({r["fold"] for r in records if r["validation_limits"] is None}),
                   brier_proxy=round(mean(d*d for r in records for d in
                                         (r["before"]-int(not r["scripted_reveal"]), r["after"]-1)), 5))
    votes = Counter(r["id"] for r in stress if r["review"])
    metrics["stress_hits_of_12"] = sum(votes[i] >= 3 for i in range(len(pairs)))
    metrics["stress_false_alerts_of_24"] = sum(votes[i] >= 3 for i in range(len(pairs), len(trials)))
    return metrics, records, stress


if __name__ == "__main__":
    rows = load()
    report = dict(script_proxy=True, human_examples=0, qualified=False, models={})
    for variant in ("prior", "length", "prefix"):
        summary, records, stress = evaluate(rows, variant)
        report["models"][variant] = dict(summary=summary, records=records, stress=stress)
        print("PASS", variant, "5 group folds, 30 before/after records, suffix invariance", summary)
    path = ROOT / "build/prefix-diagnostic.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf8")
