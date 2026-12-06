#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["cairosvg==2.9.1"]
# ///
"""Build the pipeline overview (Figure 1) as an editable SVG plus PDF/PNG.

    uv run make_pipeline.py

The figure is a schematic of abstract blocks; the only images are three
rendered appearance samples in the visual-randomization card (the same frames
as Figure 5). Text stays editable in figures/pipeline.svg.
"""
from __future__ import annotations

import base64
import html
from pathlib import Path

import cairosvg

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

# One palette for every figure of the report (see make_figures.py).
INK, MUTED, BORDER = "#202B36", "#526171", "#C8D0DA"
NEUTRAL, WHITE = "#F7F8FA", "#FFFFFF"
ACCENT, ACCENT_TEXT, ACCENT_FILL = "#76A51F", "#4E7015", "#F2F6EA"
FONT = "Liberation Sans, Arial, Helvetica, sans-serif"
TITLE, LABEL, BODY, SMALL = 24, 20.5, 18.5, 17
STROKE, FLOW = 2.2, 2.6
W, H = 1400, 512

parts: list[str] = []


def rect(x, y, w, h, fill=WHITE, stroke=BORDER, r=8, sw=STROKE):
    parts.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def text(x, y, lines, size=BODY, weight=400, fill=INK, anchor="middle", leading=None):
    if isinstance(lines, str):
        lines = [lines]
    leading = leading or size + 4
    spans = "".join(
        f'<tspan x="{x}" y="{y + i * leading}">{html.escape(s)}</tspan>'
        for i, s in enumerate(lines)
    )
    parts.append(
        f'<text font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}">{spans}</text>'
    )


def card(x, y, w, h, title=None, body=(), accent=False, fill=None, title_size=LABEL,
         body_fill=INK, body_size=BODY):
    """Rounded block with a bold title and centred body lines."""
    rect(x, y, w, h, fill=fill or (ACCENT_FILL if accent else WHITE),
         stroke=ACCENT if accent else BORDER)
    body = [body] if isinstance(body, str) else list(body)
    n_title = 0 if title is None else (1 if isinstance(title, str) else len(title))
    block = n_title * (title_size + 4) + len(body) * (body_size + 4)
    cy = y + (h - block) / 2
    if title is not None:
        text(x + w / 2, cy + title_size * 0.82, title, size=title_size, weight=700)
        cy += n_title * (title_size + 4)
    if body:
        text(x + w / 2, cy + body_size * 0.86, body, size=body_size, fill=body_fill)


def arrow(points, head=True, r=10):
    """Polyline with rounded bends and an optional arrowhead."""
    d = f"M {points[0][0]},{points[0][1]}"
    for i in range(1, len(points) - 1):
        (x0, y0), (x1, y1), (x2, y2) = points[i - 1], points[i], points[i + 1]

        def toward(ax, ay, bx, by):
            dx, dy = bx - ax, by - ay
            n = max((dx * dx + dy * dy) ** 0.5, 1e-6)
            k = min(r, n / 2)
            return ax + dx / n * k, ay + dy / n * k

        ax, ay = toward(x1, y1, x0, y0)
        bx, by = toward(x1, y1, x2, y2)
        d += f" L {ax:.1f},{ay:.1f} Q {x1},{y1} {bx:.1f},{by:.1f}"
    d += f" L {points[-1][0]},{points[-1][1]}"
    marker = ' marker-end="url(#head)"' if head else ""
    parts.append(
        f'<path d="{d}" fill="none" stroke="{MUTED}" stroke-width="{FLOW}" '
        f'stroke-linecap="round" stroke-linejoin="round"{marker}/>'
    )


def stage(n, x0, x1, title):
    rect(x0, 4, 30, 30, fill=ACCENT, stroke=ACCENT, r=6)
    text(x0 + 15, 26.5, str(n), size=20, weight=700, fill=WHITE)
    text(x0 + 40, 28, title, size=TITLE, weight=700, anchor="start")
    parts.append(
        f'<line x1="{x0}" y1="46" x2="{x1}" y2="46" stroke="{BORDER}" stroke-width="{STROKE}"/>'
    )


TOP, BOT = 62, 500

# ---------------------------------------------------------------- stage 1
stage(1, 0, 392, "Reference generation")
card(0, TOP, 150, 44, body="Task instruction", fill=NEUTRAL)
arrow([(75, TOP + 44), (75, 132)])
card(0, 134, 150, 84, title=["LLM coding", "agent"], accent=True)
# The agent calls the tools and reads their results back.
parts.append(
    f'<path d="M 75,222 L 75,246" fill="none" stroke="{MUTED}" stroke-width="{FLOW}" '
    f'marker-start="url(#tail)" marker-end="url(#head)"/>'
)
rect(0, 250, 150, 250, fill=NEUTRAL)
text(75, 277, "Shared tools", size=LABEL, weight=700)
for i, lines in enumerate((["Text-to-", "motion"], ["Motion", "augmentation"], ["Contact IK"])):
    card(10, 292 + i * 66, 130, 58, body=lines, body_size=SMALL)

tasks = (
    ("Pick", ("reach", "grasp", "lift"), "object pose"),
    ("Pick and place", ("grasp", "carry", "place"), "object + basket pose"),
    ("Open drawer", ("reach", "grasp", "pull"), "drawer articulation"),
)
for i, (name, phases, obj) in enumerate(tasks):
    y = TOP + i * 152
    rect(186, y, 206, 134)
    text(289, y + 28, name, size=LABEL, weight=700)
    for j, phase in enumerate(phases):
        rect(196 + j * 64, y + 42, 58, 30, fill=NEUTRAL, r=6, sw=1.6)
        text(225 + j * 64, y + 63, phase, size=SMALL)
    text(289, y + 97, "robot joints +", size=SMALL, fill=MUTED)
    text(289, y + 119, obj, size=SMALL, fill=ACCENT_TEXT, weight=700)
    arrow([(150, 176), (168, 176), (168, y + 67), (184, y + 67)])
    arrow([(392, y + 67), (410, y + 67), (410, 281)], head=False)
arrow([(410, 281), (426, 281)])

# ---------------------------------------------------------------- stage 2
stage(2, 428, 745, "Physical teacher")
rect(428, TOP, 317, BOT - TOP, fill=NEUTRAL)
card(444, 78, 285, 92, title="RL teacher (PPO)",
     body=["co-tracks robot and object"], accent=True)
for x, top_lines, bottom_lines in (
    (444, ["Latent residual", "64-D"], ["Frozen SONIC", "controller"]),
    (595, ["Finger residual", "40-D"], ["Wuji hand", "drives"]),
):
    cx = x + 67
    arrow([(cx, 170), (cx, 196)])
    card(x, 198, 134, 64, body=top_lines, body_size=SMALL)
    arrow([(cx, 262), (cx, 288)])
    card(x, 290, 134, 64, body=bottom_lines, body_size=SMALL)
    arrow([(cx, 354), (cx, 380)])
card(444, 382, 285, 102, title="Physics simulation",
     body=["29 body + 40 finger targets", "contact-driven object"], body_size=SMALL)
arrow([(745, 121), (768, 121)])

# ---------------------------------------------------------------- stage 3
stage(3, 770, 1030, "Dataset dump")
card(770, TOP, 260, 118, title="Success filter", body=["keep rollouts that pass", "the task predicate"],
     body_size=SMALL)
arrow([(900, 180), (900, 212)])
text(912, 202, "replay states", size=SMALL, fill=MUTED, anchor="start")
rect(770, 214, 260, 134)
text(900, 242, "Visual randomization", size=LABEL, weight=700)
# Three appearance samples of the same scene, taken from the Figure 5 frames.
for j, frame in enumerate(("pick_and_place_0005", "pick_and_place_0015", "pick_and_place_0020")):
    x = 782 + j * 82
    data = base64.b64encode((ROOT / "source_assets/randomization" / f"{frame}.png").read_bytes()).decode()
    parts.append(
        f'<clipPath id="tile{j}"><rect x="{x}" y="256" width="78" height="44" rx="5"/></clipPath>'
        f'<image x="{x}" y="256" width="78" height="44" preserveAspectRatio="xMidYMid slice" '
        f'clip-path="url(#tile{j})" href="data:image/png;base64,{data}"/>'
    )
    rect(x, 256, 78, 44, fill="none", r=5, sw=1.6)
text(900, 330, "materials · lighting · camera", size=SMALL, fill=MUTED)
arrow([(900, 348), (900, 380)])
text(912, 370, "export", size=SMALL, fill=MUTED, anchor="start")
card(770, 382, 260, 118, title="LeRobot episodes",
     body=["ego RGB · body state", "104-D applied action"], body_size=SMALL)
arrow([(1030, 441), (1073, 441)])
text(1051, 430, "train", size=SMALL, fill=MUTED)

# ---------------------------------------------------------------- stage 4
stage(4, 1075, 1400, "Visual student")
rect(1075, TOP, 325, BOT - TOP, fill=NEUTRAL)
for i, label in enumerate(("Ego RGB", "Body joints", "Gravity")):
    y = 78 + i * 56
    card(1089, y, 112, 46, body=label, body_size=SMALL)
    arrow([(1201, y + 23), (1223, y + 23)])
card(1225, 78, 161, 158, title="Student policy",
     body=["Diffusion policy", "or GR00T N1.7"], accent=True, body_size=SMALL)
arrow([(1305, 236), (1305, 264)])
card(1089, 266, 297, 44, body="Action chunk · 104-D")
for x, lines in ((1089, ["64 SONIC tokens", "to frozen decoder"]),
                 (1246, ["40 hand targets", "to Wuji drives"])):
    arrow([(x + 70, 310), (x + 70, 334)])
    card(x, 336, 140, 62, body=lines, body_size=SMALL)
    arrow([(x + 70, 398), (x + 70, 422)])
card(1089, 424, 297, 62, title="Closed-loop control",
     body=["simulation and real G1"], body_size=SMALL)

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    f'font-family="{FONT}">'
    f'<defs>'
    f'<marker id="head" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.2" markerHeight="5.2" '
    f'orient="auto"><path d="M 0,1 L 9.5,5 L 0,9 z" fill="{MUTED}"/></marker>'
    f'<marker id="tail" viewBox="0 0 10 10" refX="1.5" refY="5" markerWidth="5.2" markerHeight="5.2" '
    f'orient="auto"><path d="M 10,1 L 0.5,5 L 10,9 z" fill="{MUTED}"/></marker>'
    f'</defs>'
    f'<rect width="{W}" height="{H}" fill="{WHITE}"/>' + "".join(parts) + "</svg>"
)
(FIG / "pipeline.svg").write_text(svg)
cairosvg.svg2pdf(bytestring=svg.encode(), write_to=str(FIG / "pipeline.pdf"))
cairosvg.svg2png(bytestring=svg.encode(), write_to=str(FIG / "pipeline.png"), output_width=4236)
print("wrote", FIG / "pipeline.pdf")
