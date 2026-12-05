"""Parameter analysis: how the overbooking cap (MAX_OVERBOOK) changes utilisation and overflow.
Re-runs the ml/eval.py overbooking simulation (same held-out appointments, seed 7, limit 40, 300 days) for several caps.
Writes experiments/eval/overbook_sensitivity.json and docs/charts/c10_cap_*.png"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend")); sys.path.insert(0, str(ROOT / "ml"))
import eval as ev  # noqa: E402  (ml/eval.py)

C, DAYS = 40, 300


def run(te, cap):
    pool = te.sample(frac=1, random_state=ev.SEED).reset_index(drop=True)
    util, over, extra = [], [], []
    i = 0
    for _ in range(DAYS):
        booked, exp, j = [], 0.0, i
        while len(booked) < int(C * (1 + cap)):
            r = pool.iloc[j % len(pool)]
            if exp + (1 - r["p"]) > C:
                break
            booked.append(r); exp += 1 - r["p"]; j += 1
        att = sum(1 - r["no_show"] for r in booked)
        util.append(min(att, C) / C); over.append(att > C); extra.append(len(booked) - C)
        i = (i + C * 2) % (len(pool) - C * 3)
    return {"cap": cap, "utilisation": round(float(np.mean(util)), 4), "overflow_days_rate": round(float(np.mean(over)), 4),
            "mean_extra_bookings": round(float(np.mean(extra)), 2)}


def main():
    te = ev.noshow_holdout()
    rows = [run(te, c) for c in (0.0, 0.05, 0.10, 0.15, 0.20, 0.30)]
    (ROOT / "experiments" / "eval" / "overbook_sensitivity.json").write_text(json.dumps(rows, indent=2))
    for r in rows:
        print(r)
    out = ROOT / "docs" / "charts"
    x = [f"{int(r['cap'] * 100)}%" for r in rows]
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(6, 3.5))
    b = ax.bar(x, [r["utilisation"] * 100 for r in rows], color=["#9ca3af", "#3b82f6", "#3b82f6", "#2f9e6b", "#3b82f6", "#3b82f6"])
    for bar in b:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), f"{bar.get_height():.1f}", ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, 105); ax.set_xlabel("Overbooking cap above the OP limit (selected: 15%)"); ax.set_ylabel("Utilisation (%)"); ax.set_title("Utilisation vs overbooking cap")
    fig.tight_layout(); fig.savefig(out / "c10_cap_utilisation.png", dpi=150, facecolor="white"); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6, 3.5))
    b = ax.bar(x, [r["overflow_days_rate"] * 100 for r in rows], color=["#9ca3af", "#3b82f6", "#3b82f6", "#2f9e6b", "#ef4444", "#ef4444"])
    for bar in b:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), f"{bar.get_height():.1f}", ha="center", va="bottom", fontsize=9)
    ax.set_xlabel("Overbooking cap above the OP limit (selected: 15%)"); ax.set_ylabel("Days with more attendees than the limit (%)"); ax.set_title("Overflow vs overbooking cap")
    fig.tight_layout(); fig.savefig(out / "c10_cap_overflow.png", dpi=150, facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    main()
