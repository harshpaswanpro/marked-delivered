"""One rider's morning round, and three ways to choose which drops need a photo. web/model.js is the same model."""
import math

import numpy as np

RULES = ["none", "random", "distance", "learned", "all"]
KEEP = ("dist", "gap", "weak", "top", "new", "behind")


def rng(seed):
    """mulberry32, so that Python and the browser draw the same numbers."""
    s = (seed * 2654435761) & 0xFFFFFFFF

    def u():
        nonlocal s
        s = (s + 0x6D2B79F5) & 0xFFFFFFFF
        t = ((s ^ (s >> 15)) * (s | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    def n():
        a, b = u(), u()
        return math.sqrt(-2 * math.log(1 - a)) * math.cos(2 * math.pi * b)

    return u, n


def draw(c, seed):
    """Everything about the morning that does not depend on the check, so each check meets the same morning."""
    u, n = rng(seed)
    per_floor = c["homes"] // (c["blocks"] * c["floors"])
    homes = []
    new = u() < c["new_route"]
    for i in range(c["homes"]):
        homes.append({"new": new, "top": c["floors"] - 1 - (i // per_floor) % c["floors"] == c["floors"] - 1, "weak": u() < c["weak_address"], "step": max(45, c["step_s"][0] + c["step_s"][1] * n()), "skip": u(), "lie": u(), "how": u(), "batch": u(), "far": u(), "e": n(), "f": n(), "quick": u(), "pick": u(), "photo": u(), "back": u(), "complain": u()})
    return homes


def features(o, i, n):
    return [1.0, o["dist"] / 20, 1.0 if o["gap"] < 20 else 0.0, o["weak"] * 1.0, o["top"] * 1.0, o["new"] * 1.0, max(0.0, o["behind"]) / 10]


def score(coef, o, i, n):
    return sum(a * b for a, b in zip(coef, features(o, i, n)))


def play(c, homes, rule="none", coef=None, line=None):
    """Walk the round. Each home ends as ok, late, told (customer told it did not come) or wrong (app says delivered, no milk)."""
    t, out, s, how = 0.0, [], c["skip"], c["false_how"]
    for i, h in enumerate(homes):
        behind = (t - i * c["step_s"][0]) / 60
        z = s["base"] + s["behind_10min"] * max(0, behind) / 10 + s["new_route"] * h["new"] + s["weak_address"] * h["weak"] + s["top_floor"] * h["top"]
        skipped = h["skip"] < 1 / (1 + math.exp(-z))
        o = {"weak": h["weak"], "top": h["top"], "new": h["new"], "behind": behind, "photo": False, "fixed": False}
        kind, away = "ok", 6 * h["far"]
        gap = h["step"]
        if skipped and h["lie"] < c["false_tap"]:
            if h["how"] < how["from_last_door"]:
                kind, gap, away = "last", 4 + 10 * h["quick"], 12 + 30 * h["far"]
            elif h["how"] < how["from_last_door"] + how["from_gate"]:
                kind, gap, away = "gate", 25 + 40 * h["quick"], 30 + 40 * h["far"]
            else:
                kind = "door"
        elif skipped:
            kind = "told"
        elif h["batch"] < c["batch_tap"]:
            o["batch"], gap, away = True, 4 + 10 * h["quick"], 8 + 25 * h["far"]
        t += h["step"] if kind in ("ok", "door") else max(gap, 25)
        o["gap"] = gap
        o["dist"] = math.hypot(away + c["gps_error_m"] * h["e"], c["gps_error_m"] * h["f"])
        ask = kind != "told" and (rule == "all" or (rule == "random" and h["pick"] < line) or (rule == "distance" and o["dist"] > line) or (rule == "learned" and score(coef, o, i, len(homes)) > line))
        o["truth"] = kind
        state = {"ok": "ok", "told": "told"}.get(kind, "wrong")
        if ask:
            o["photo"] = True
            t += c["photo"]["seconds"]
            if state == "wrong" and h["photo"] < c["photo"]["catches_wrong_door" if kind == "door" else "catches"]:
                t += c["return_trip"]["seconds"]
                o["fixed"] = h["back"] < c["return_trip"]["success"]
                state = "ok" if o["fixed"] else "told"
        o["t"] = c["start"] + t / 60
        if state == "ok" and o["t"] > c["deadline"]:
            state = "late"
        o["state"] = state
        o["complaint"] = h["complain"] < (c["complains"] if state == "wrong" else c["wrong_complaint"])
        out.append(o)
    return out


def learn(c):
    """Logistic regression on past rounds. The label is a customer complaint, not the truth, because that is all a company sees."""
    X, y, d = [], [], []
    for s in range(200001, 200001 + c["past_rounds"]):
        r = play(c, draw(c, s))
        for i, o in enumerate(r):
            if o["truth"] != "told":
                X.append(features(o, i, len(r)))
                y.append(o["complaint"])
                d.append(o["dist"])
    X, y = np.array(X), np.array(y, float)
    w = np.zeros(X.shape[1])
    for _ in range(25):
        p = 1 / (1 + np.exp(-X @ w))
        w += np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + 1e-3 * np.eye(len(w)), X.T @ (y - p) - 1e-3 * w)
    q = np.linspace(0, 1, 201)
    return {"coef": w.tolist(), "score_q": np.quantile(X @ w, q).tolist(), "dist_q": np.quantile(d, q).tolist()}


def cut(m, rule, share):
    if rule == "random":
        return share
    q = m["score_q" if rule == "learned" else "dist_q"]
    x = (1 - share) * 200
    k = min(199, int(x))
    return q[k] + (q[k + 1] - q[k]) * (x - k)


def compare(c, m, rounds=None, share=None):
    share = c["photo_share"] if share is None else share
    days = [draw(c, s) for s in range(1, (rounds or c["test_rounds"]) + 1)]
    res = {}
    for rule in RULES:
        line = cut(m, rule, share) if rule not in ("none", "all") else None
        t = dict.fromkeys(("ok", "late", "told", "wrong", "photo", "minutes"), 0.0)
        for h in days:
            r = play(c, h, rule, m["coef"], line)
            for o in r:
                t[o["state"]] += 1
                t["photo"] += o["photo"]
            t["minutes"] += r[-1]["t"] - c["start"]
        n = len(days) * c["homes"] / 1000
        res[rule] = {k: v / (n if k != "minutes" else len(days)) for k, v in t.items()}
    return res
