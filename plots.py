"""Charts: overall accuracy on both test sets, and per-field accuracy on the hand-written set."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from schema import FIELDS

PLOTS = Path(__file__).parent / "plots"
COLORS = ["#9ca3af", "#fca5a5", "#60a5fa", "#2563eb", "#7c3aed"]


def overall(results):
    sets = list(results["sets"])
    setups = list(results["sets"][sets[0]])
    fig, ax = plt.subplots(figsize=(11, 4.6))
    w = 0.8 / len(setups)
    for i, s in enumerate(setups):
        vals = [results["sets"][st][s]["all_fields_correct"] for st in sets]
        bars = ax.bar(np.arange(len(sets)) + i * w, vals, w, color=COLORS[i % len(COLORS)], label=s)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.0%}", ha="center", fontsize=8)
    labels = [f"{st}\n({results['sets'][st][setups[0]]['n']} emails)" for st in sets]
    ax.set_xticks(np.arange(len(sets)) + w * (len(setups) - 1) / 2)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("emails with ALL 9 fields correct")
    ax.set_title(f"Claim email → JSON ({results.get('model') or 'rules only'})")
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(PLOTS / "overall.png", dpi=150)
    plt.close(fig)


def per_field(results, set_name="handwritten"):
    if set_name not in results["sets"]:
        return
    setups = list(results["sets"][set_name])
    fig, ax = plt.subplots(figsize=(12, 5.0))
    w = 0.8 / len(setups)
    for i, s in enumerate(setups):
        vals = [results["sets"][set_name][s]["by_field"][f] for f in FIELDS]
        ax.bar(np.arange(len(FIELDS)) + i * w, vals, w, color=COLORS[i % len(COLORS)], label=s)
    ax.set_xticks(np.arange(len(FIELDS)) + w * (len(setups) - 1) / 2)
    ax.set_xticklabels(FIELDS, rotation=20, fontsize=8)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("accuracy")
    ax.set_title(f"Per-field accuracy on the {set_name} emails (styles no rule was written for)")
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(PLOTS / "per_field_handwritten.png", dpi=150)
    plt.close(fig)


def make_plots(results):
    PLOTS.mkdir(exist_ok=True)
    overall(results)
    per_field(results)
