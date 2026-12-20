"""Plate A, checked on 11-30: (1) did the wrap fog over the wells without NaCl because they lack NaCl, or
because of where they sit on the plate? Each well's change under the wrap in run 1 (0.2-4.7 h) is set
against the NaCl wells around it. (2) Did the 20 mM controls stay white through the photos taken through
the wrap? Each is set against the wells around it in every one of those photos.
Inputs: wells_by_photo.csv.gz (measure.py) and ../hand_fill_drops.csv. Needs numpy and scipy."""
import csv, gzip, sys, numpy as np
from collections import defaultdict
from scipy.stats import mannwhitneyu, wilcoxon
W, COMP = sys.argv[1:3]
comp = {r['well']: r for r in csv.DictReader(open(COMP))}
wells = list(comp)
nacl = {w: comp[w]['nacl_M'] == '1' for w in wells}
ba = {w: float(comp[w]['ba_mM']) for w in wells}; so4 = {w: float(comp[w]['so4_mM']) for w in wells}
si = {w: (float(comp[w]['si_barite_pitzer_25C']) if comp[w]['si_barite_pitzer_25C'] else None) for w in wells}
ctrl = [w for w in wells if 'control' in comp[w]['role']]
d = defaultdict(dict); hours, seg = {}, {}
for r in csv.DictReader(gzip.open(W, 'rt')):
    if r['well'] in comp:
        d[r['file']][r['well']] = float(r['L_mean']); hours[r['file']] = float(r['hours']); seg[r['file']] = int(r['segment'])
files = sorted(d, key=lambda f: hours[f])
R = 'ABCDEFGH'
def around(w, want=lambda n: True):
    r, c = R.index(w[0]), int(w[1:])
    out = [R[r + a] + str(c + b) for a in (-1, 0, 1) for b in (-1, 0, 1)
           if (a or b) and 0 <= r + a < 8 and 1 <= c + b <= 12]
    return [n for n in out if n in comp and want(n)]
# common-mode reference: wells with NaCl that can't precipitate (blanks, one ion, SI < 0), so it holds no fog
clear = [w for w in wells if nacl[w] and w not in ctrl and (not ba[w] or not so4[w] or si[w] < 0)]
no = [w for w in wells if not nacl[w]]; yes = [w for w in wells if nacl[w]]
print('wells without NaCl (%d): %s' % (len(no), ' '.join(no)))
print('reference: %d clear wells with NaCl' % len(clear))
# ---- (1) run 1 under the wrap: segment 4, 0.2-4.7 h, one camera position
fs = [f for f in files if seg[f] == 4]
t = np.array([hours[f] for f in fs])
M = np.array([[d[f][w] for w in wells] for f in fs])
dM = M - M[:5].mean(0)
dM -= np.median(dM[:, [wells.index(w) for w in clear]], axis=1, keepdims=True)
end = {w: dM[-5:, i].mean() for i, w in enumerate(wells)}
a = [end[w] for w in no]; b = [end[w] for w in yes]
print('\n(1) run 1 (%.1f-%.1f h, %d photos), change in L* by its end:' % (t[0], t[-1], len(fs)))
print('  without NaCl: median %+.1f (IQR %+.1f to %+.1f)' % (np.median(a), *np.percentile(a, [25, 75])))
print('  with NaCl:    median %+.1f (IQR %+.1f to %+.1f)   Mann-Whitney p %.1e' % (np.median(b), *np.percentile(b, [25, 75]), mannwhitneyu(a, b).pvalue))
diff = {w: end[w] - np.median([end[n] for n in around(w, lambda n: nacl[n] and n not in ctrl)]) for w in no}
dd = list(diff.values())
print('  each well without NaCl minus the median of the NaCl wells around it: median %+.1f; %d of %d higher; Wilcoxon p %.1e'
      % (np.median(dd), sum(x > 0 for x in dd), len(dd), wilcoxon(dd).pvalue))
print('   ', ' '.join('%s %+.1f' % (w, x) for w, x in sorted(diff.items(), key=lambda z: -z[1])))
gap = np.median(dM[:, [wells.index(w) for w in no]], axis=1) - np.median(dM[:, [wells.index(w) for w in yes]], axis=1)
print('  median without NaCl minus median with NaCl, through run 1:')
for h in (0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.6):
    i = int(np.argmin(abs(t - h)))
    print('    %.1f h: %+.1f' % (t[i], gap[max(i - 2, 0):i + 3].mean()))
# ---- (2) the 20 mM controls in every photo through the wrap (segments 4-9)
wrap = [f for f in files if 4 <= seg[f] <= 9]
print('\n(2) the 20 mM controls against the wells around them, in all %d photos through the wrap (L*):' % len(wrap))
for w in ctrl:
    v = np.array([d[f][w] - np.median([d[f][n] for n in around(w)]) for f in wrap])
    print('  %s: lowest %+.1f, median %+.1f; first hour %+.1f, last hour %+.1f' % (w, v.min(), np.median(v), v[:30].mean(), v[-30:].mean()))
for f, lab in (('20261116_215131.jpg', 'just after the fill'), ('20261120_135140.jpg', '11-20')):
    print('  without the wrap, %s: %s' % (lab, ', '.join('%s %+.1f' % (w, d[f][w] - np.median([d[f][n] for n in around(w)])) for w in ctrl)))
