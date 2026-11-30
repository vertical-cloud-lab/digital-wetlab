"""Plate A: per-well whiteness at the end (no wrap), fog under the wrap, and time courses,
against each well's composition. Inputs: wells_by_photo.csv (measure.py) and hand_fill_drops.csv."""
import csv, sys, os, numpy as np
from collections import defaultdict
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import spearmanr, mannwhitneyu
W, COMP, OUT = sys.argv[1:4]
comp = {r['well']: r for r in csv.DictReader(open(COMP))}
wells = list(comp)
INI, FIN = '20261116_215131.jpg', '20261120_135140.jpg'
d = defaultdict(dict); hours, seg = {}, {}
for r in csv.DictReader(open(W)):
    if r['well'] in comp:
        d[r['file']][r['well']] = (float(r['L_mean']), float(r['L_std']))
        hours[r['file']] = float(r['hours']); seg[r['file']] = int(r['segment'])
files = sorted(d, key=lambda f: hours[f])
ba = {w: float(comp[w]['ba_mM']) for w in wells}; so4 = {w: float(comp[w]['so4_mM']) for w in wells}
nacl = {w: comp[w]['nacl_M'] == '1' for w in wells}
si = {w: (float(comp[w]['si_barite_pitzer_25C']) if comp[w]['si_barite_pitzer_25C'] else None) for w in wells}
VOL_ML, MW = 0.25, 233.39      # 5 drops of about 50 uL (7 drops filled a well); BaSO4 g/mol
def can_form_ug(w):
    """BaSO4 that can precipitate at equilibrium, using the well's own PHREEQC SI for the activity
    coefficients: solve (a - x)(b - x) = a*b / 10**SI."""
    a, b, s = ba[w], so4[w], si[w]
    if not a or not b or s is None or s <= 0: return 0.0
    k = a * b / 10 ** s
    x = ((a + b) - np.sqrt((a + b) ** 2 - 4 * (a * b - k))) / 2
    return x * VOL_ML * MW
def group(w):
    if 'control' in comp[w]['role']: return 'control'
    if not ba[w] or not so4[w]: return 'blank'
    if si[w] < 0: return 'undersat'
    if min(ba[w], so4[w]) >= 2: return 'both2'
    return 'pair'
inert = [w for w in wells if group(w) in ('blank', 'undersat')]
XY = {w: (9.0 * 'ABCDEFGH'.index(w[0]), 9.0 * (int(w[1:]) - 1)) for w in wells}
def design(ws): return np.array([[1, x, y, x * x, y * y, x * y] for x, y in (XY[w] for w in ws)])
def resid(f):
    ref = list(inert)
    for _ in range(3):
        A = design(ref); b = np.array([d[f][w][0] for w in ref])
        c, *_ = np.linalg.lstsq(A, b, rcond=None); r = b - A @ c; s = r.std()
        keep = [w for w, x in zip(ref, r) if abs(x) < 2.5 * s]
        if len(keep) == len(ref): break
        ref = keep
    p = design(wells) @ c
    return {w: d[f][w][0] - q for w, q in zip(wells, p)}, s
rfin, sfin = resid(FIN); rini, sini = resid(INI)
# within-run changes (stitched across same-run jumps), common mode removed with the inert wells
RUNS = {'run 1': [4], 'run 2': [5, 6, 7], 'run 3': [8, 9]}
tc = {}
for name, segs in RUNS.items():
    fs = [f for f in files if seg[f] in segs]
    M = np.array([[d[f][w][0] for w in wells] for f in fs]); S = np.array([[d[f][w][1] for w in wells] for f in fs])
    sg = np.array([seg[f] for f in fs])
    for k in range(1, len(fs)):
        if sg[k] != sg[k - 1]: M[k:] += M[k - 1] - M[k]; S[k:] += S[k - 1] - S[k]
    dM = M - M[:5].mean(0); dS = S - S[:5].mean(0)
    dM -= np.median(dM[:, [wells.index(w) for w in inert]], axis=1, keepdims=True)
    tc[name] = (np.array([hours[f] for f in fs]), dM, dS)
fog1 = {w: tc['run 1'][1][-5:, i].mean() for i, w in enumerate(wells)}          # run-1 brightening
drops3 = {w: tc['run 3'][2][-5:, i].mean() for i, w in enumerate(wells)}        # run-3 texture rise
# ---- table
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'plate_a_wells.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['well', 'role', 'ba_mM', 'so4_mM', 'nacl_M', 'si_barite_pitzer_25C', 'baso4_can_form_ug_at_250uL',
                 'whiteness_end_no_wrap', 'whiteness_start_no_wrap', 'brightening_run1_under_wrap', 'texture_rise_run3_under_wrap'])
    for w in wells:
        c = comp[w]
        wr.writerow([w, c['role'], c['ba_mM'], c['so4_mM'], c['nacl_M'], c['si_barite_pitzer_25C'], '%.1f' % can_form_ug(w),
                     '%.1f' % rfin[w], '%.1f' % rini[w], '%.1f' % fog1[w], '%.1f' % drops3[w]])
# ---- statistics printed for the write-up
pairs = [w for w in wells if group(w) in ('both2', 'pair', 'undersat')]
m = np.array([can_form_ug(w) for w in pairs]); e = np.array([rfin[w] for w in pairs])
print('end whiteness: inert sd %.1f; start sd %.1f' % (sfin, sini))
print('spearman end whiteness vs BaSO4 that can form (64 pairs): rho %.2f p %.1e' % spearmanr(m, e))
print('spearman end whiteness vs SI (64 pairs): rho %.2f p %.1e' % spearmanr([si[w] for w in pairs], e))
print('spearman end whiteness vs min(Ba,SO4) (64 pairs): rho %.2f p %.1e' % spearmanr([min(ba[w], so4[w]) for w in pairs], e))
hi = [w for w in pairs if si[w] >= 2.0]
print('  among SI>=2 pairs (n=%d): vs mass rho %.2f p %.2g; vs SI rho %.2f p %.2g' % (len(hi), *spearmanr([can_form_ug(w) for w in hi], [rfin[w] for w in hi]), *spearmanr([si[w] for w in hi], [rfin[w] for w in hi])))
for g in ('control', 'both2', 'pair', 'undersat', 'blank'):
    ws = [w for w in wells if group(w) == g]
    print('%-9s n=%2d end median %+.1f (range %+.1f..%+.1f)  start median %+.1f  change median %+.1f' % (
        g, len(ws), np.median([rfin[w] for w in ws]), min(rfin[w] for w in ws), max(rfin[w] for w in ws),
        np.median([rini[w] for w in ws]), np.median([rfin[w] - rini[w] for w in ws])))
b2 = [w for w in wells if group(w) == 'both2']
print('both2 above 2 sd of the clear wells at the end:', sorted([w for w in b2 if rfin[w] > 2 * sfin], key=lambda w: -rfin[w]))
print('both2 not:', [(w, round(rfin[w], 1)) for w in b2 if rfin[w] <= 2 * sfin])
print('other wells above 2 sd:', [(w, comp[w]['role'], round(rfin[w], 1)) for w in wells if group(w) not in ('control', 'both2') and rfin[w] > 2 * sfin])
no = [w for w in wells if not nacl[w]]; yes = [w for w in wells if nacl[w]]
print('run-1 brightening: no NaCl median %+.1f (n=%d), NaCl %+.1f (n=%d), MWU p %.1e' % (np.median([fog1[w] for w in no]), len(no), np.median([fog1[w] for w in yes]), len(yes), mannwhitneyu([fog1[w] for w in no], [fog1[w] for w in yes]).pvalue))
print('run-3 texture rise: no NaCl median %+.1f, NaCl %+.1f, MWU p %.1e' % (np.median([drops3[w] for w in no]), np.median([drops3[w] for w in yes]), mannwhitneyu([drops3[w] for w in no], [drops3[w] for w in yes]).pvalue))
print('water blanks run1/run3:', [(w, round(fog1[w], 1), round(drops3[w], 1)) for w in wells if comp[w]['role'] == 'water blank'])
print('NaCl blanks run1/run3:', [(w, round(fog1[w], 1), round(drops3[w], 1)) for w in wells if comp[w]['role'] == 'NaCl blank'])
top3 = sorted(wells, key=lambda w: -drops3[w])[:20]
print('top-20 run-3 texture rise:', [(w, 'noNaCl' if not nacl[w] else 'NaCl') for w in top3])
nb2 = {g: [w for w in b2 if nacl[w] == g] for g in (True, False)}
print('both2 end whiteness: NaCl', sorted((round(rfin[w], 1), w) for w in nb2[True]), ' no NaCl', sorted((round(rfin[w], 1), w) for w in nb2[False]))
# ---- figures
BLUE, ORANGE, AQUA, GREY, INK, INK2 = '#257de0', '#f47230', '#00b894', '#9a9a9a', '#191919', '#666666'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False})
# Fig 1: scatter of end whiteness vs BaSO4 that can form
fig, ax = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={'width_ratios': [1.35, 1]})
def xval(w): return max(can_form_ug(w), 0.3)
for w in wells:
    g = group(w)
    if g == 'blank': continue
    col = BLUE if nacl[w] else ORANGE; mk = 's' if g == 'control' else 'o'
    ax[0].scatter(xval(w), rfin[w], s=46 if g != 'control' else 60, c=col, marker=mk, edgecolors='white', linewidths=1.2, zorder=3)
bl = [w for w in wells if group(w) == 'blank']
ax[0].scatter([0.3] * len(bl), [rfin[w] for w in bl], s=40, facecolors='none', edgecolors=GREY, linewidths=1.2, zorder=2)
ax[0].axhspan(-2 * sfin, 2 * sfin, color='#efefef', zorder=0)
ax[0].set_xscale('log'); ax[0].set_xlim(0.2, 2500)
ax[0].set_xticks([0.3, 1, 10, 100, 1000]); ax[0].set_xticklabels(['none', '1', '10', '100', '1000'])
ax[0].set_xlabel('Barium sulfate the well can make (µg, for 250 µL)'); ax[0].set_ylabel('Whiteness on 11-20, wrap off\n(L* above clear wells at the same spot)')
for w, dx, dy in [('G8', 6, 0), ('D5', 6, -2), ('C7', 6, 0), ('A9', 6, -4), ('F12', -30, 4), ('D12', -32, -2), ('B12', -30, 2),
                  ('D6', 6, 2), ('E5', 6, 2), ('E1', 6, -6), ('C2', 6, -2), ('B5', 6, -3), ('A1', 6, 0), ('C12', 6, 0), ('D8', 6, 0)]:
    ax[0].annotate(w, (xval(w), rfin[w]), xytext=(dx, dy), textcoords='offset points', fontsize=8, color=INK2, va='center')
ax[0].text(0.21, 2 * sfin + 1, 'band: ±2 SD of the clear wells', fontsize=8, color=INK2)
from matplotlib.lines import Line2D
h = [Line2D([], [], marker='o', ls='', color=BLUE, label='1 M NaCl'), Line2D([], [], marker='o', ls='', color=ORANGE, label='no NaCl'),
     Line2D([], [], marker='s', ls='', color=INK2, label='20 mM controls'), Line2D([], [], marker='o', ls='', mfc='none', mec=GREY, label='blanks, single ion')]
ax[0].legend(handles=h, frameon=False, fontsize=8, loc='upper left')
ax[0].set_title('More barium sulfate possible, whiter well', fontsize=11, color=INK, loc='left')
for w in wells:
    if si[w] is None: continue
    col = BLUE if nacl[w] else ORANGE; mk = 's' if group(w) == 'control' else 'o'
    ax[1].scatter(si[w], rfin[w], s=40, c=col, marker=mk, edgecolors='white', linewidths=1.2, zorder=3)
ax[1].axhspan(-2 * sfin, 2 * sfin, color='#efefef', zorder=0); ax[1].axvline(0, color='#cccccc', lw=1)
ax[1].set_xlabel('Saturation index of barite (PHREEQC, 25 °C)'); ax[1].set_title('Saturation index alone sorts it less well', fontsize=11, color=INK, loc='left')
for w in ('B9', 'H6', 'D8'):
    ax[1].annotate(w, (si[w], rfin[w]), xytext=(5, -6), textcoords='offset points', fontsize=8, color=INK2)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'whiteness_vs_composition.png'), dpi=130); plt.close(fig)
# Fig 2: plate maps
fig, ax = plt.subplots(1, 3, figsize=(15, 3.6))
rowsL = 'ABCDEFGH'
def plate(axi, val, cmap, vmin, vmax, title, label_fn, cbl):
    grid = np.full((8, 12), np.nan)
    for w in wells: grid[rowsL.index(w[0]), int(w[1:]) - 1] = val(w)
    im = axi.imshow(grid, cmap=cmap, vmin=vmin, vmax=vmax)
    for w in wells:
        axi.text(int(w[1:]) - 1, rowsL.index(w[0]), label_fn(w), ha='center', va='center', fontsize=6.3,
                 color='white' if (val(w) - vmin) / (vmax - vmin) > 0.6 else INK)
    for i in range(8):
        for j in range(12):
            if (rowsL[i] + str(j + 1)) not in comp: axi.text(j, i, '·', ha='center', va='center', color=GREY)
    axi.set_xticks(range(12)); axi.set_xticklabels(range(1, 13), fontsize=7); axi.set_yticks(range(8)); axi.set_yticklabels(list(rowsL), fontsize=7)
    axi.tick_params(length=0); [s.set_visible(False) for s in axi.spines.values()]
    axi.set_title(title, fontsize=10, color=INK, loc='left')
    cb = fig.colorbar(im, ax=axi, fraction=0.03, pad=0.02); cb.set_label(cbl, fontsize=8); cb.outline.set_visible(False)
def lab_comp(w):
    if group(w) == 'blank': return ('Ba' if ba[w] else '') + ('S' if so4[w] else '') + ('·' if not ba[w] and not so4[w] else '')
    return '%g\n%g' % (ba[w], so4[w])
plate(ax[0], lambda w: np.log10(max(can_form_ug(w), 0.5)), 'Blues', np.log10(0.5), np.log10(1500), 'Barium sulfate it can make (top: mM Ba, bottom: mM SO₄)', lab_comp, 'log10 µg')
plate(ax[1], lambda w: max(rfin[w], 0), 'Purples', 0, 50, 'Whiteness on 11-20, wrap off', lambda w: '%.0f' % rfin[w], 'L* above clear wells (0 or less: white)')
plate(ax[2], lambda w: drops3[w], 'Oranges', 0, 6, 'Drops on the wrap by 11-19 (texture rise, run 3)', lambda w: ('no\nNaCl' if not nacl[w] else ''), 'rise in L* spread')
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'plate_maps.png'), dpi=130, bbox_inches='tight'); plt.close(fig)
# Fig 3: time courses under the wrap
fig, ax = plt.subplots(1, 1, figsize=(11, 3.8))
sets = [('water blanks (no NaCl)', [w for w in wells if comp[w]['role'] == 'water blank'], ORANGE),
        ('NaCl blanks', [w for w in wells if comp[w]['role'] == 'NaCl blank'], BLUE),
        ('2–4 mM of both, with NaCl', [w for w in b2 if nacl[w]], AQUA),
        ('20 mM controls', [w for w in wells if group(w) == 'control'], INK2)]
for name, (t, dM, dS) in tc.items():
    for lab, ws, col in sets:
        idx = [wells.index(w) for w in ws]
        y = np.median(dM[:, idx], axis=1)
        ax.plot(t, y, color=col, lw=2, label=lab if name == 'run 1' else None)
ax.axhline(0, color='#cccccc', lw=1)
for a, b in ((4.7, 15.3), (19.3, 35.1)):
    ax.axvspan(a, b, color='#f3f3f3', zorder=0); ax.text((a + b) / 2, ax.get_ylim()[1] * 0.85 if ax.get_ylim()[1] > 0 else 1, 'no photos', ha='center', fontsize=8, color=INK2)
ax.set_xlabel('Hours from the first photo of the plate (11-16 21:49 local)'); ax.set_ylabel('Change in L* within each run\n(median of the group)')
ax.legend(frameon=False, fontsize=8, ncol=4, loc='upper center', bbox_to_anchor=(0.5, -0.22))
ax.set_title('Under the wrap, only the wells without NaCl changed, and they fog up: water blanks included', fontsize=10.5, color=INK, loc='left')
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'under_wrap_time_course.png'), dpi=130); plt.close(fig)
oth = [w for w in wells if group(w) in ('pair', 'undersat', 'blank')]
print('change start->end, both2 vs the rest (no controls): MWU p %.1e' % mannwhitneyu([rfin[w] - rini[w] for w in b2], [rfin[w] - rini[w] for w in oth]).pvalue)
print('both2 start residuals:', sorted((round(rini[w], 1), w) for w in b2))
print('figures written')
