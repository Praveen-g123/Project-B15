"""Result charts for the documents. Reads experiments/**/metrics.json and recomputes two diagnostics
(severity confusion matrix with the same seed as ml/eval.py, no-show ROC + reliability on the same hold-out split)."""
import json
import random
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend")); sys.path.insert(0, str(ROOT / "ml"))
OUT = ROOT / "docs" / "charts"; OUT.mkdir(parents=True, exist_ok=True)
M = json.loads((ROOT / "experiments" / "eval" / "metrics.json").read_text())
G, B, O, R, GR = "#2f9e6b", "#3b82f6", "#f59e0b", "#ef4444", "#9ca3af"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
LEVELS = ["mild", "moderate", "severe", "critical"]


def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / f"{name}.png", dpi=150, facecolor="white"); plt.close(fig); print("wrote", name)


def labels(ax, bars, fmt="{:.1f}"):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), fmt.format(b.get_height()), ha="center", va="bottom", fontsize=9)


def charts_from_metrics():
    s = M["objective_3_severity"]
    fig, ax = plt.subplots(figsize=(6, 3.6))
    x = np.arange(2); w = 0.35
    a = [s["condition_model_held_out_3_symptoms"]["top1_accuracy"] * 100, s["condition_model_held_out_full_symptoms"]["top1_accuracy"] * 100]
    b = [s["condition_model_held_out_3_symptoms"]["top3_accuracy"] * 100, s["condition_model_held_out_full_symptoms"]["top3_accuracy"] * 100]
    labels(ax, ax.bar(x - w / 2, a, w, color=B, label="Top-1"), "{:.1f}%"); labels(ax, ax.bar(x + w / 2, b, w, color=G, label="Top-3"), "{:.1f}%")
    ax.set_xticks(x, ["3 reported symptoms\n(n = 305)", "all symptoms\n(n = 61)"]); ax.set_ylim(0, 112); ax.set_ylabel("Accuracy (%)")
    ax.set_title("Condition model on held-out symptom combinations"); ax.legend(frameon=False, loc="lower right")
    save(fig, "c01_condition_accuracy")

    fig, ax = plt.subplots(figsize=(6, 3.6))
    v = [s["at_or_above_reference_by_level"][k] * 100 for k in LEVELS]
    labels(ax, ax.bar(LEVELS, v, color=[G, B, O, R]), "{:.1f}%"); ax.set_ylim(0, 112)
    ax.set_ylabel("Graded at or above reference (%)"); ax.set_xlabel("Reference acuity of the condition")
    ax.set_title("Severity: cases not under-triaged, by reference level"); save(fig, "c02_severity_by_level")

    ob = M["objective_2_calibrated_overbooking"]
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    labels(ax, ax.bar(["Fixed booking\n(limit 40)", "Calibrated\noverbooking"], [ob["utilisation_fixed_booking"] * 100, ob["utilisation_calibrated_overbooking"] * 100], color=[GR, G], width=0.55), "{:.1f}%")
    ax.set_ylim(0, 105); ax.set_ylabel("Slot utilisation (%)"); ax.set_title(f"Utilisation over {ob['simulated_days']} simulated days\n(overflow on {ob['overflow_days_rate'] * 100:.0f}% of days)")
    save(fig, "c03_utilisation")

    r4 = M["objective_4_recommendation"]
    fig, axs = plt.subplots(1, 2, figsize=(7, 3.4))
    labels(axs[0], axs[0].bar(["MediQueue", "Nearest"], [r4["load_cv_mediqueue"], r4["load_cv_nearest_policy"]], color=[G, GR], width=0.55), "{:.2f}")
    axs[0].set_title("Load spread (CV, lower is better)"); axs[0].set_ylim(0, 1.25)
    labels(axs[1], axs[1].bar(["MediQueue", "Nearest"], [r4["max_load_mediqueue"] * 100, r4["max_load_nearest_policy"] * 100], color=[G, GR], width=0.55), "{:.0f}%")
    axs[1].axhline(100, color=R, ls="--", lw=1); axs[1].text(1.45, 108, "OP limit", color=R, fontsize=8, ha="right")
    axs[1].set_title("Busiest hospital's day-1 load"); axs[1].set_ylim(0, 680); axs[1].set_ylabel("% of OP limit")
    save(fig, "c04_load_spread")

    q = M["objective_5_queue_wait"]
    fig, ax = plt.subplots(figsize=(6, 3.6))
    labels(ax, ax.bar(["Naive\nposition x consult", "No-show\naware", "After live\nupdate"], [q["wait_mae_min_naive_position_x_consult"], q["wait_mae_min_no_show_aware"], q["wait_mae_min_after_live_update_mid_session"]], color=[GR, B, G], width=0.55), "{:.1f}")
    ax.set_ylabel("Wait-estimate MAE (min)"); ax.set_title("Waiting-time error (150 queues x 60 patients)"); ax.set_ylim(0, 30)
    save(fig, "c05_wait_mae")

    sev = M["objective_1_online_booking"]["requests_by_severity"]
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    labels(ax, ax.bar(list(sev), list(sev.values()), color=[G, B, O, R], width=0.6), "{:.0f}")
    ax.set_ylabel("Simulated requests"); ax.set_title("Severity mix of the 1,200 simulated requests"); ax.set_ylim(0, 640)
    save(fig, "c06_severity_mix")

    o2 = M["objective_2_limits_and_quotas"]
    fig, ax = plt.subplots(figsize=(6, 3.4))
    items = [("Hard-cap\nviolations", o2["hard_cap_violations"]), ("Expected-attendance\nviolations", o2["expected_attendance_violations"]), ("Emergency-quota\nviolations", o2["emergency_quota_violations"]),
             ("Moved to a\nlater day", o2["moved_to_later_day"])]
    labels(ax, ax.bar([i[0] for i in items], [i[1] for i in items], color=[G, G, G, B], width=0.6), "{:.0f}")
    ax.set_ylim(0, 230); ax.set_title("Stress test: 400 requests/day vs 368 slots/day"); ax.set_ylabel("Count")
    save(fig, "c07_constraints")


def severity_confusion():
    from app.services import triage
    from common import load_symptom_rows
    rng = random.Random(7)
    rows = load_symptom_rows()
    acuity = {}
    for line in (ROOT / "data" / "disease_acuity.csv").read_text().splitlines()[1:]:
        d, lv = line.rsplit(",", 1); acuity[triage.clean_disease(d)] = lv
    uniq = sorted({(d, tuple(s)) for d, s in rows})
    cm = np.zeros((4, 4), int)
    for d, syms in uniq:
        for _ in range(3):
            sub = rng.sample(list(syms), min(3, len(syms)))
            cm[LEVELS.index(acuity[triage.clean_disease(d)]), LEVELS.index(triage.classify(sub)["severity"])] += 1
    fig, ax = plt.subplots(figsize=(5.4, 4.4))
    im = ax.imshow(cm, cmap="Greens")
    for i in range(4):
        for j in range(4):
            ax.text(j, i, cm[i, j], ha="center", va="center", color="white" if cm[i, j] > cm.max() / 2 else "black")
    ax.set_xticks(range(4), LEVELS); ax.set_yticks(range(4), LEVELS)
    ax.set_xlabel("Predicted severity"); ax.set_ylabel("Reference acuity"); ax.set_title(f"Severity vs reference acuity (n = {cm.sum()})")
    save(fig, "c08_severity_confusion")
    json.dump(cm.tolist(), open(OUT / "severity_confusion.json", "w"))
    print("diag agreement", np.trace(cm) / cm.sum())


def noshow_curves():
    import joblib
    from sklearn.metrics import roc_curve, roc_auc_score
    from sklearn.model_selection import train_test_split
    from common import NOSHOW_FEATURES, load_noshow
    df = load_noshow()
    X, y = df[NOSHOW_FEATURES], df["no_show"].values
    _, Xte, _, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    p = joblib.load(ROOT / "models" / "noshow_model.joblib")["model"].predict_proba(Xte)[:, 1]
    fpr, tpr, _ = roc_curve(yte, p)
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.8))
    axs[0].plot(fpr, tpr, color=G, lw=2, label=f"AUC = {roc_auc_score(yte, p):.3f}"); axs[0].plot([0, 1], [0, 1], color=GR, ls="--")
    axs[0].set_xlabel("False-positive rate"); axs[0].set_ylabel("True-positive rate"); axs[0].set_title("No-show model ROC"); axs[0].legend(frameon=False, loc="lower right")
    edges = np.quantile(p, np.linspace(0, 1, 11)); xs, ys = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (p >= lo) & (p <= hi)
        if m.sum():
            xs.append(p[m].mean()); ys.append(yte[m].mean())
    axs[1].plot([0, 0.5], [0, 0.5], color=GR, ls="--", label="perfect"); axs[1].plot(xs, ys, "o-", color=B, label="calibrated model")
    axs[1].set_xlabel("Predicted no-show probability"); axs[1].set_ylabel("Observed no-show rate"); axs[1].set_title("Reliability (decile bins)"); axs[1].legend(frameon=False)
    save(fig, "c09_noshow_roc_calibration")
    print("recomputed AUC", round(roc_auc_score(yte, p), 4), "n_test", len(yte))


if __name__ == "__main__":
    charts_from_metrics()
    severity_confusion()
    noshow_curves()
