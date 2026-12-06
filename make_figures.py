#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib", "numpy", "Pillow"]
# ///
"""Build the image and chart figures of the report at their printed size.

    uv run make_figures.py        # figures 2-7
    uv run make_pipeline.py       # figure 1 (vector schematic)

Every figure shares the palette and typeface of make_pipeline.py. Frames come
unmodified from source_assets/ (see keyframe_manifest.json and
randomization_manifest.json); nothing is recolored, warped, or synthesized.
"""
from pathlib import Path
import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

INK, MUTED, BORDER = "#202B36", "#526171", "#C8D0DA"
ACCENT, ACCENT_TEXT, ACCENT_LIGHT = "#76A51F", "#4E7015", "#BCD38C"
NEUTRAL_BAR = "#9AA6B4"
FULL, COLUMN = 7.06, 3.40  # printed widths in inches
SMALL, LABEL = 7.0, 8.0

plt.rcParams.update({
    "font.family": ["Liberation Sans", "DejaVu Sans"],
    "font.size": SMALL, "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.edgecolor": BORDER, "axes.linewidth": 0.8,
    "text.color": INK, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK,
    # Keep source image pixels intact in the PDF; text and geometry stay vector.
    "image.interpolation": "none", "image.resample": False,
})

# Matched original-video frames replace presentation frames where available.
OVERRIDES = json.loads((ROOT / "high_resolution_sources.json").read_text())["overrides"]


def source_image(path):
    return Image.open(ROOT / OVERRIDES.get(str(path), {}).get("path", path))


def save(fig, name):
    fig.savefig(FIG / f"{name}.pdf", dpi=600)
    fig.savefig(FIG / f"{name}.png", dpi=600)
    plt.close(fig)


def strip(rows, name, width=FULL, aspect=9 / 16, left=0.22, gap=0.035, top=0.0,
          col_titles=None, groups=None):
    """Grid of frames. rows = [(row label, [(image path, corner tag), ...]), ...]."""
    ncol = len(rows[0][1])
    group_gap = 0.10 if groups else 0.0
    n_groups = len(groups) if groups else 1
    head = 0.17 if (col_titles or groups) else top
    panel_w = (width - left - gap * (ncol - 1) - group_gap * (n_groups - 1)) / ncol
    panel_h = panel_w * aspect
    height = head + len(rows) * panel_h + gap * (len(rows) - 1)
    fig = plt.figure(figsize=(width, height))
    per_group = ncol // n_groups
    for r, (label, frames) in enumerate(rows):
        y = height - head - (r + 1) * panel_h - r * gap
        for c, (path, tag) in enumerate(frames):
            x = left + c * (panel_w + gap) + (c // per_group) * group_gap
            ax = fig.add_axes([x / width, y / height, panel_w / width, panel_h / height])
            ax.imshow(source_image(path), aspect="auto")
            ax.set_xticks([]); ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_edgecolor(BORDER); spine.set_linewidth(0.8)
            if tag:
                ax.text(0.03, 0.05, tag, transform=ax.transAxes, fontsize=6.3, color="white",
                        va="bottom", ha="left",
                        bbox=dict(boxstyle="round,pad=0.22", fc=INK, ec="none", alpha=0.72))
            if r == 0 and col_titles:
                ax.set_title(col_titles[c], fontsize=LABEL, color=INK, pad=3.5)
        if label:
            fig.text((left - 0.07) / width, (y + panel_h / 2) / height, label, rotation=90,
                     ha="center", va="center", fontsize=LABEL, weight="bold")
    if groups:
        for g, title in enumerate(groups):
            x0 = left + g * per_group * (panel_w + gap) + g * group_gap
            x1 = x0 + per_group * panel_w + (per_group - 1) * gap
            fig.text((x0 + x1) / 2 / width, 1 - 0.075 / height, title, ha="center", va="center",
                     fontsize=LABEL, weight="bold")
    save(fig, name)


keyframes = {c["name"]: c for c in json.loads((ROOT / "keyframe_manifest.json").read_text())["clips"]}


def clip_frames(name):
    return [(f["path"], f"{f['time_seconds']:.1f} s") for f in keyframes[name]["frames"]]


# Figure 2: the three tasks.
strip([("Pick", clip_frames("pick")),
       ("Pick and place", clip_frames("pick_and_place")),
       ("Open drawer", clip_frames("drawer"))], "tasks")

# Figure 3: agent-built kinematic references in the interactive viewer.
strip([("", [("source_assets/slide-008.jpg", None), ("source_assets/slide-007.jpg", None)])],
      "references", width=COLUMN, aspect=1018 / 1200, left=0.0,
      col_titles=["Pick-and-place reference", "Drawer reference"])

# Figure 4: one physical teacher rollout.
strip([("", [(f"source_assets/teacher_episode00/third_person_{i:04d}.png", None)
             for i in (0, 350, 700)])],
      "physical_teacher", width=COLUMN, aspect=3 / 4, left=0.0,
      col_titles=["Start", "Grasp", "Lift and hold"])

# Figure 5: appearance variation in the dataset dump.
randomization = json.loads((ROOT / "randomization_manifest.json").read_text())
strip([(clip["title"], [(f["path"], None) for f in clip["frames"]])
       for clip in randomization["clips"]], "visual_randomization")

# Figure 7: two real-robot pick trials, four frames each.
strip([("", clip_frames("hardware_trial1") + clip_frames("hardware_trial2"))],
      "hardware", aspect=16 / 9, left=0.0, groups=["Real-robot trial 1", "Real-robot trial 2"])

# Figure 6: closed-loop success of the visual students.
rows = [("Pick", "DP", 15, 20), ("Pick", "N1.7 ES", 17, 20), ("Pick", "N1.7 CR", 13, 30),
        ("Pick and place", "DP", 10, 20), ("Pick and place", "N1.7 ES", 13, 20),
        ("Pick and place", "N1.7 CR", 9, 20),
        ("Open drawer", "DP", 11, 20), ("Open drawer", "N1.7 ES", 8, 20),
        ("Open drawer", "N1.7 CR", 6, 20)]
with (ROOT / "presentation_results.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["task", "student", "successes", "trials", "fraction"])
    for task, model, k, n in rows:
        w.writerow([task, model, k, n, k / n])

colors = {"DP": NEUTRAL_BAR, "N1.7 ES": ACCENT, "N1.7 CR": ACCENT_LIGHT}
fig, axs = plt.subplots(1, 3, figsize=(COLUMN, 1.72), sharey=True)
for ax, task in zip(axs, ["Pick", "Pick and place", "Open drawer"]):
    for i, (_, model, k, n) in enumerate(r for r in rows if r[0] == task):
        p = k / n
        ax.bar(i, p, width=0.66, color=colors[model])
        ax.text(i, p + 0.025, f"{100 * p:.0f}%", ha="center", va="bottom", fontsize=SMALL,
                weight="bold")
    ax.set_xticks(range(3), ["DP", "N1.7\nES", "N1.7\nCR"])
    ax.set_ylim(0, 1.0)
    ax.set_yticks(np.arange(0, 1.01, 0.25), [f"{v}%" for v in range(0, 101, 25)])
    ax.set_title(task, fontsize=LABEL, weight="bold", pad=4)
    ax.grid(axis="y", color=BORDER, linewidth=0.5, alpha=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=2.5)
    ax.spines[["top", "right", "left"]].set_visible(False)
axs[0].set_ylabel("Closed-loop success")
fig.subplots_adjust(left=0.135, right=0.995, bottom=0.185, top=0.885, wspace=0.10)
save(fig, "results")
print("wrote figures 2-7")
