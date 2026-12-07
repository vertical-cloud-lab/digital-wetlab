# Poster chart: each plate A well's saturation index (x) against the barium sulfate it can form (y, log),
# marked by whether a deposit showed in the 72 h photo. Same classification as docs/hiyer-poster/make_figure.py
# on claude/issue-99-20261207-2239: seen = whiteness above 2 SD of the 25 clear wells; "glare" = the wells the
# plate A README says reflections hide. Data: plate_a_wells.csv from PR 84 at 263ca34.
import csv, statistics, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

src, out = sys.argv[1:3]
rows = list(csv.DictReader(open(src)))
num = lambda r, k: float(r[k])
GLARE = {'C2', 'G2', 'C4', 'B5', 'B10', 'F12', 'D12', 'B12', 'A6', 'F11', 'C12', 'H12'}
clear = [num(r, 'whiteness_end_no_wrap') for r in rows
         if r['role'] in ('NaCl blank', 'water blank', 'barium only', 'sulfate only')
         or (r['role'].startswith('pair') and num(r, 'si_barite_pitzer_25C') < 0)]
T = 2 * statistics.pstdev(clear)
W = []
for r in rows:
    if not (r['role'].startswith('pair') or r['role'] == 'positive control'):
        continue
    si, m, w = num(r, 'si_barite_pitzer_25C'), num(r, 'baso4_can_form_ug_at_250uL'), num(r, 'whiteness_end_no_wrap')
    if si <= 0:
        continue                      # can form nothing; off the log axis (none showed a deposit)
    W.append(dict(well=r['well'], si=si, m=m, st='glare' if r['well'] in GLARE else ('seen' if w > T else 'not')))
groups = {}
for x in W:
    groups.setdefault((round(x['si'], 2), round(x['m'], 1)), []).append(x)
for g in groups.values():
    g.sort(key=lambda x: x['well'])
    for i, x in enumerate(g):
        x['xp'] = x['si'] + (i - (len(g) - 1) / 2) * 0.062

plt.rcParams.update({'font.family': 'Liberation Sans', 'font.size': 15, 'axes.edgecolor': '#666666',
                     'xtick.color': '#444444', 'ytick.color': '#444444', 'axes.labelcolor': '#191919'})
ORANGE, GREYF, INK, INK2, BAND = '#f47230', '#9c9c9c', '#191919', '#666666', '#dcebfc'
fig, ax = plt.subplots(figsize=(7.1, 5.0), dpi=300)
ax.axhspan(12, 110, color=BAND, lw=0, zorder=0)
for yv in (12, 110):
    ax.axhline(yv, color=INK2, lw=1.0, ls=(0, (4, 3)), zorder=1)
ax.text(0.08, 36, "camera's limit:\nsomewhere in\n12–110 µg", fontsize=13.5, color=INK, va='center', linespacing=1.05)
sty = {'seen': dict(fc=ORANGE, ec=INK), 'not': dict(fc='white', ec=INK), 'glare': dict(fc=GREYF, ec=INK)}
for x in W:
    ax.scatter(x['xp'], x['m'], s=70, facecolor=sty[x['st']]['fc'], edgecolor=sty[x['st']]['ec'], lw=1.0, zorder=4)
by = {x['well']: x for x in W}
def note(t, xy, xyt, ha='left'):
    ax.annotate(t, xy=xy, xytext=xyt, fontsize=13.5, color=INK, ha=ha, va='center', zorder=6,
                arrowprops=dict(arrowstyle='-', color=INK2, lw=1.0, shrinkA=2, shrinkB=5))
note('E1, F4, G5: deposit', (by['F4']['xp'], 227), (0.95, 420), ha='left')
note('E3: nothing seen', (by['E3']['xp'], 11.7), (1.55, 2.6), ha='left')
note('20 mM controls', (by['C7']['xp'], 1160), (2.15, 1500), ha='left')
ax.set_yscale('log'); ax.set_xlim(-0.1, 5.0); ax.set_ylim(0.3, 3500)
ax.set_yticks([1, 10, 100, 1000]); ax.set_yticklabels(['1', '10', '100', '1,000'])
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.set_xlabel('Saturation index of barite (how supersaturated)')
ax.set_ylabel('Barium sulfate the well\ncan form (µg)')
h = [Line2D([], [], ls='', marker='o', ms=9, mfc=ORANGE, mec=INK, label='deposit at 72 h'),
     Line2D([], [], ls='', marker='o', ms=9, mfc='white', mec=INK, label='nothing seen'),
     Line2D([], [], ls='', marker='o', ms=9, mfc=GREYF, mec=INK, label='glare, can’t tell')]
ax.legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=3, frameon=False, fontsize=13.5,
          handletextpad=0.2, columnspacing=1.0)
fig.tight_layout(pad=0.3)
fig.savefig(out, dpi=300)
print('saved', out, 'threshold', round(T, 2), 'wells', len(W))
