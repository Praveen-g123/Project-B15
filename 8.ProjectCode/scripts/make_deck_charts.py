"""Three extra summary charts used on the decks (all values from the project's own metrics / base paper)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "charts"
M = json.loads((ROOT / "experiments" / "eval" / "metrics.json").read_text())
G, B, GR, O = "#2f9e6b", "#3b82f6", "#9ca3af", "#f59e0b"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10})


def lab(ax, bars, fmt):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), fmt.format(b.get_height()), ha="center", va="bottom", fontsize=9)


# base paper occupancy (values quoted from the base paper's results text)
fig, ax = plt.subplots(figsize=(6.6, 4.4))
lab(ax, ax.bar(["Hospital's own\nschedule", "ILP + ML model\n(base paper)"], [52.26, 56.29], color=[GR, B], width=0.5), "{:.2f}%")
ax.set_ylim(0, 70); ax.set_ylabel("Average occupancy rate (%)"); ax.set_title("Base paper [1]: occupancy, three specialties of one hospital")
fig.tight_layout(); fig.savefig(OUT / "c11_basepaper_occupancy.png", dpi=150, facecolor="white"); plt.close(fig)

# dataset splits
tm = json.loads((ROOT / "experiments" / "triage_metrics.json").read_text())
nm = json.loads((ROOT / "experiments" / "noshow_metrics.json").read_text())
fig, axs = plt.subplots(1, 2, figsize=(8, 3.8))
lab(axs[0], axs[0].bar(["train", "test"], [tm["unique_train_combinations"], tm["unique_test_combinations"]], color=[B, O], width=0.5), "{:.0f}")
axs[0].set_title("Symptom combinations (unique)"); axs[0].set_ylim(0, 290)
lab(axs[1], axs[1].bar(["train", "test"], [nm["n_train"], nm["n_test"]], color=[B, O], width=0.5), "{:,.0f}")
axs[1].set_title("No-show appointments"); axs[1].set_ylim(0, 100000)
fig.tight_layout(); fig.savefig(OUT / "c12_dataset_splits.png", dpi=150, facecolor="white"); plt.close(fig)

# preliminary results summary
s = M["objective_3_severity"]["condition_model_held_out_3_symptoms"]; ob = M["objective_2_calibrated_overbooking"]; q = M["objective_5_queue_wait"]
fig, axs = plt.subplots(1, 3, figsize=(10, 3.8))
lab(axs[0], axs[0].bar(["top-1", "top-3"], [s["top1_accuracy"] * 100, s["top3_accuracy"] * 100], color=[B, G], width=0.5), "{:.1f}%")
axs[0].set_title("Condition accuracy\n(3 symptoms)"); axs[0].set_ylim(0, 112)
lab(axs[1], axs[1].bar(["fixed", "overbooking"], [ob["utilisation_fixed_booking"] * 100, ob["utilisation_calibrated_overbooking"] * 100], color=[GR, G], width=0.5), "{:.1f}%")
axs[1].set_title("Utilisation (%)"); axs[1].set_ylim(0, 105)
lab(axs[2], axs[2].bar(["naive", "no-show\naware", "live\nupdate"], [q["wait_mae_min_naive_position_x_consult"], q["wait_mae_min_no_show_aware"], q["wait_mae_min_after_live_update_mid_session"]], color=[GR, B, G], width=0.5), "{:.1f}")
axs[2].set_title("Wait-estimate MAE (min)"); axs[2].set_ylim(0, 30)
fig.tight_layout(); fig.savefig(OUT / "c13_prelim_summary.png", dpi=150, facecolor="white"); plt.close(fig)
print("ok")
