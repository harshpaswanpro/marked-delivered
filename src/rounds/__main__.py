"""Learn the score, compare the checks and write reports/, assets/ and web/data.json."""
import json
from pathlib import Path

import matplotlib
import yaml

from .model import compare, learn

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
C = yaml.safe_load((ROOT / "config.yml").read_text())


def main():
    m = learn(C)
    out = {f"{s:.0%}": compare(C, m, share=s) for s in (0.05, 0.1, 0.2)}
    bad_gps = {**C, "gps_error_m": 25}
    out["gps error 25 m"] = compare(bad_gps, learn(bad_gps))
    few = {**C, "past_rounds": 100}
    out["100 past rounds"] = compare(few, learn(few))
    (ROOT / "reports/results.json").write_text(json.dumps({"model": m["coef"], **out}, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps({"config": C, "model": m, "poor": learn(bad_gps)}))
    fig, ax = plt.subplots(figsize=(8, 3.4), dpi=150)
    shares = [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4]
    rows = [compare(C, m, rounds=600, share=max(s, 1e-6)) for s in shares]
    for k, name, col in (("random", "Photos at random", "#8a94a0"), ("distance", "Farthest from the door", "#c58a1c"), ("learned", "Learned score", "#235fa4")):
        y = [r[k]["wrong"] if s else r["none"]["wrong"] for s, r in zip(shares, rows)]
        ax.plot([100 * s for s in shares], y, color=col, lw=2.4)
        ax.text(41, y[-1], name, color=col, va="center")
    ax.set(xlim=(0, 53), ylim=(0, None), xlabel="Drops where the rider is asked for a photo (%)", ylabel="Wrongly marked delivered,\nper 1,000 orders")
    ax.set_xticks(range(0, 41, 10))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "assets/photos.png")
    for k, r in out.items():
        print(k)
        for a, b in r.items():
            print("  ", a, {x: round(y, 1) for x, y in b.items()})


if __name__ == "__main__":
    main()
