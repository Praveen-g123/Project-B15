"""Column-width figures (3.4 in) for the IEEE paper, plus cropped screenshots."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "ieee"; OUT.mkdir(parents=True, exist_ok=True)
M = json.loads((ROOT / "experiments" / "eval" / "metrics.json").read_text())
S = json.loads((ROOT / "experiments" / "eval" / "overbook_sensitivity.json").read_text())
G, B, GR, R = "#2f9e6b", "#3b82f6", "#9ca3af", "#ef4444"
plt.rcParams.update({"font.size": 6.5, "font.family": "DejaVu Serif", "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6})

# Fig. 3 - three panels
fig, axs = plt.subplots(1, 3, figsize=(3.45, 1.75), gridspec_kw={"width_ratios": [1.35, 1, 1]})
x = [f"{int(r['cap'] * 100)}" for r in S]
ax = axs[0]
ax.bar(x, [r["utilisation"] * 100 for r in S], color=[GR, B, B, G, B, B], width=0.65)
ax.set_ylim(60, 100); ax.set_xlabel("overbooking cap (%)"); ax.set_ylabel("utilisation (%)")
ax2 = ax.twinx(); ax2.plot(x, [r["overflow_days_rate"] * 100 for r in S], "o-", color=R, lw=0.9, ms=2.2)
ax2.set_ylim(0, 45); ax2.spines["right"].set_visible(True); ax2.tick_params(colors=R, labelsize=5.5); ax2.set_ylabel("overflow days (%)", color=R, fontsize=5.5, labelpad=1)
ax.set_title("(a) cap sweep", fontsize=6.5)
q = M["objective_5_queue_wait"]; vals = [q["wait_mae_min_naive_position_x_consult"], q["wait_mae_min_no_show_aware"], q["wait_mae_min_after_live_update_mid_session"]]
axs[1].bar(["naive", "no-show\naware", "live"], vals, color=[GR, B, G], width=0.6)
for i, v in enumerate(vals):
    axs[1].text(i, v + 0.4, f"{v:.1f}", ha="center", fontsize=5.5)
axs[1].set_ylim(0, 30); axs[1].set_ylabel("wait MAE (min)"); axs[1].set_title("(b) wait error", fontsize=6.5); axs[1].tick_params(axis="x", labelsize=5.2)
r4 = M["objective_4_recommendation"]
axs[2].bar(["MediQ.", "nearest"], [r4["max_load_mediqueue"] * 100, r4["max_load_nearest_policy"] * 100], color=[G, GR], width=0.55)
axs[2].axhline(100, color=R, lw=0.7, ls="--"); axs[2].text(1.45, 112, "limit", color=R, fontsize=5.2, ha="right")
for i, v in enumerate([100, 587]):
    axs[2].text(i, v + 12, f"{v}%", ha="center", fontsize=5.5)
axs[2].set_ylim(0, 680); axs[2].set_ylabel("busiest hospital load (%)"); axs[2].set_title("(c) load", fontsize=6.5)
fig.tight_layout(pad=0.3, w_pad=0.5); fig.savefig(OUT / "fig3_results.png", dpi=300, facecolor="white"); plt.close(fig)

# screenshots cropped to the application area (no sidebar)
shots = ROOT / "docs" / "screenshots"
im = Image.open(shots / "05_book_hospitals.png").convert("RGB"); im.crop((256, 140, 1440, 1040)).save(OUT / "fig4_hospitals.png")
im = Image.open(shots / "10_console_queue.png").convert("RGB"); im.crop((256, 60, 1440, 975)).save(OUT / "fig5_console.png")
print("ok")
