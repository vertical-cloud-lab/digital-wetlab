"""Poster figure: on plate A, the barium sulfate a well could form decided whether the camera saw
a deposit, more than how supersaturated the well was.

Every number comes from plate A's per-well table (plate_a_wells.csv, copied unchanged from PR 84's
branch at 263ca34: docs/baso4-sop-3d/protocol/plate-a-results/plate_a_wells.csv):

- x: each well's saturation index of barite, PHREEQC pitzer.dat at 25 C (si_barite_pitzer_25C);
- y: the barium sulfate it can form in 250 uL (baso4_can_form_ug_at_250uL);
- seen: whiteness on 11-20, wrap off (whiteness_end_no_wrap), above +2 SD of the 25 clear wells,
  the plate A analysis's band;
- "glare, can't tell": the wells the plate A README says reflections hide (its points 2 and 3 and
  the before/after caption). D8 reads above the band, and the README gives no cause; it is labelled.

Pairs with SI < 0 can form nothing and are left off the log axis (none of the nine showed a deposit).

Usage: python make_figure.py plate_a_wells.csv out_dir
"""

import csv
import statistics
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

CSV_PATH = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

# The plate A README's reading of the close-ups: reflections cover these wells' floors.
GLARE = {"C2", "G2", "C4", "B5", "B10", "F12", "D12", "B12", "A6", "F11", "C12", "H12"}
SEEN_LOW, SEEN_HIGH = 12.0, 110.0  # ug: the detection-limit bracket the plate A analysis gives

# Palette: the dataviz skill's reference instance (text inks, sequential blue steps,
# categorical slot 2 for the "seen" state, a neutral grey).
SURFACE, TEXT, TEXT2 = "#ffffff", "#191919", "#666666"
BLUE_100, BLUE_200 = "#cce3fd", "#9dc8f7"
ORANGE, GLARE_FILL = "#f47230", "#9c9c9c"

rows = list(csv.DictReader(CSV_PATH.open()))


def num(r, k):
    return float(r[k])


clear = [num(r, "whiteness_end_no_wrap") for r in rows
         if r["role"] in ("NaCl blank", "water blank", "barium only", "sulfate only")
         or (r["role"].startswith("pair") and num(r, "si_barite_pitzer_25C") < 0)]
THRESH = 2 * statistics.pstdev(clear)
print(f"clear wells n={len(clear)}; seen if whiteness > {THRESH:.1f} L*")

wells = []
for r in rows:
    if not (r["role"].startswith("pair") or r["role"] == "positive control"):
        continue
    si = num(r, "si_barite_pitzer_25C")
    mass = num(r, "baso4_can_form_ug_at_250uL")
    w = num(r, "whiteness_end_no_wrap")
    if si <= 0:
        continue
    state = "glare" if r["well"] in GLARE else ("seen" if w > THRESH else "not")
    wells.append(dict(well=r["well"], si=si, mass=mass, nacl=r["nacl_M"] == "1", state=state, w=w))

for lo, hi, name in [(0, SEEN_LOW + 0.5, "<=12 ug"), (100, 120, "110-117 ug"), (200, 1e9, ">=227 ug")]:
    sel = [x for x in wells if lo < x["mass"] <= hi and x["state"] != "glare"]
    print(f"{name}: {sum(x['state'] == 'seen' for x in sel)} of {len(sel)} readable wells seen; "
          f"SI {min(x['si'] for x in sel):.2f}-{max(x['si'] for x in sel):.2f}; seen: "
          + ", ".join(x["well"] for x in sel if x["state"] == "seen"))

# Replicates share (SI, mass); offset them slightly sideways so each well shows.
groups = {}
for x in wells:
    groups.setdefault((round(x["si"], 2), round(x["mass"], 1), x["nacl"]), []).append(x)
for g in groups.values():
    g.sort(key=lambda x: x["well"])
    n = len(g)
    for i, x in enumerate(g):
        x["xp"] = x["si"] + (i - (n - 1) / 2) * 0.058

plt.rcParams.update({"font.size": 15, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(10.5, 8.2), dpi=300)
fig.patch.set_facecolor(SURFACE)
XL, YL = (-0.15, 5.0), (0.25, 3000)

ax.axhspan(SEEN_LOW, SEEN_HIGH, color=BLUE_100, zorder=0, lw=0)
ax.axhspan(SEEN_HIGH, YL[1], color=BLUE_200, zorder=0, lw=0)
ax.axhline(SEEN_LOW, color=TEXT2, lw=1.0, ls="--", zorder=1)
ax.axhline(SEEN_HIGH, color=TEXT2, lw=1.0, ls="--", zorder=1)
ax.text(XL[0] + 0.08, 36, "Camera's limit is\nsomewhere in this band\n(12–110 µg)", fontsize=12.5, color=TEXT,
        va="center", ha="left")

style = {
    "seen": dict(fc=ORANGE, ec=TEXT),
    "not": dict(fc="#ffffff", ec=TEXT),
    "glare": dict(fc=GLARE_FILL, ec=TEXT),
}
for x in wells:
    st = style[x["state"]]
    ax.scatter([x["xp"]], [x["mass"]], marker="o" if x["nacl"] else "D", s=110 if x["nacl"] else 95,
               facecolor=st["fc"], edgecolor=st["ec"], linewidth=1.2, zorder=5)


def note(text, xy, xytext, ha="left"):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=12, color=TEXT, ha=ha, va="center", zorder=6,
                arrowprops=dict(arrowstyle="-", color=TEXT2, lw=1.0, shrinkA=2, shrinkB=6),
                bbox=dict(boxstyle="round,pad=0.25", fc=SURFACE, ec="none", alpha=0.9))


by = {x["well"]: x for x in wells}
note("20 mM controls:\nwhite at once", (by["C7"]["xp"], 1160), (3.0, 1500), ha="right")
note("E4, D6 (SI 2.9, 116 µg):\ndeposit", (by["D6"]["xp"], 116), (1.55, 235), ha="right")
note("A3, E3, B6 (SI 3.2–3.4, 12 µg):\nnothing seen", (by["B6"]["xp"], 11.7), (2.15, 3.6), ha="center")
note("D8: cause\nunknown", (by["D8"]["xp"], 1.2), (1.2, 0.55), ha="center")

ax.set_yscale("log")
ax.set_xlim(*XL)
ax.set_ylim(*YL)
ax.set_yticks([1, 10, 100, 1000], ["1", "10", "100", "1,000"])
ax.minorticks_off()
ax.set_xlabel("Saturation index of barite (PHREEQC, 25 °C): how supersaturated")
ax.set_ylabel("Barium sulfate the well can form (µg in 250 µL)")
for s in ax.spines.values():
    s.set_color(TEXT2)
ax.tick_params(colors=TEXT, length=4)

handles = [
    Line2D([], [], marker="o", ls="", ms=10, mfc=ORANGE, mec=TEXT, label="Deposit seen at 72 h"),
    Line2D([], [], marker="o", ls="", ms=10, mfc="#ffffff", mec=TEXT, label="No deposit seen"),
    Line2D([], [], marker="o", ls="", ms=10, mfc=GLARE_FILL, mec=TEXT, label="Glare, can't tell"),
    Line2D([], [], marker="o", ls="", ms=10, mfc="#ffffff", mec=TEXT2, label="1 M NaCl"),
    Line2D([], [], marker="D", ls="", ms=9, mfc="#ffffff", mec=TEXT2, label="No NaCl"),
]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=5, fontsize=11.5,
          frameon=False, handletextpad=0.25, columnspacing=1.0)
fig.tight_layout()
out_png = OUT / "visible_vs_supersaturated.png"
fig.savefig(out_png, dpi=300, facecolor=SURFACE)
print("wrote", out_png)
