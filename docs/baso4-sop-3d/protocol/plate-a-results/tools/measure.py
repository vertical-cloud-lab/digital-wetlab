"""Measure every well in every plate photo (quarter scale).
Segments start at each view_jump in photos.csv; each segment's first photo is registered to the
11-20 photo with SIFT, and every photo is aligned to its segment's first photo by phase correlation."""
import cv2, numpy as np, csv, json, sys, os
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reg import register
PHOTOS, CSV, HJSON, OUT = sys.argv[1:5]
WELLS = [r + str(c) for c in range(1, 13) for r in 'ABCDEFGH']
PL = np.array([[9.0 * 'ABCDEFGH'.index(w[0]), 9.0 * (int(w[1:]) - 1)] for w in WELLS])
R_IN = 10                      # px radius of the disk measured at each well centre (quarter scale)
rows = [r for r in csv.DictReader(open(CSV)) if r['taken_utc']]
FINAL = '20261120_135140.jpg'
def load(f): return cv2.imread(os.path.join(PHOTOS, f), cv2.IMREAD_REDUCED_COLOR_4)
fin = load(FINAL)
Hpf = np.array(json.load(open(HJSON))['H_plate_to_img'])
Cf = cv2.perspectiveTransform(PL[None], Hpf)[0]
mask = np.zeros(fin.shape[:2], np.uint8)
cv2.fillConvexPoly(mask, cv2.convexHull(Cf.astype(np.float32)).astype(np.int32), 255)
mask = cv2.dilate(mask, np.ones((61, 61), np.uint8))
# segments
segs, cur = [], []
for r in rows:
    if r['view_jump'] == 'yes' and cur: segs.append(cur); cur = []
    cur.append(r)
segs.append(cur)
yy, xx = np.mgrid[-R_IN:R_IN + 1, -R_IN:R_IN + 1]; DISK = (xx ** 2 + yy ** 2) <= R_IN ** 2
def pc_gray(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = g[150:1100, 100:780]
    return g * cv2.createHanningWindow(g.shape[::-1], cv2.CV_32F)
def measure(args):
    f, C = args
    im = load(f)
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0] * 100 / 255.0
    out = []
    for (x, y) in C:
        xi, yi = int(round(x)), int(round(y))
        if not (R_IN <= xi < L.shape[1] - R_IN and R_IN <= yi < L.shape[0] - R_IN):
            out.append((float('nan'),) * 6); continue
        p = L[yi - R_IN:yi + R_IN + 1, xi - R_IN:xi + R_IN + 1][DISK]
        b = im[yi - R_IN:yi + R_IN + 1, xi - R_IN:xi + R_IN + 1][DISK].astype(np.float32)
        out.append((float(p.mean()), float(p.std()), float(np.percentile(p, 90)), *map(float, b.mean(0)[::-1])))
    return f, out
def seg_job(seg):
    ref = load(seg[0]['file'])
    if seg[0]['file'] == FINAL:
        H = np.eye(3); n = -1
    else:
        H, n, _ = register(ref, fin, mask)
    Cref = cv2.perspectiveTransform(Cf[None], np.linalg.inv(H))[0]
    g0 = pc_gray(ref)
    jobs = []
    for r in seg:
        im = ref if r['file'] == seg[0]['file'] else load(r['file'])
        (dx, dy), resp = cv2.phaseCorrelate(g0, pc_gray(im))
        jobs.append((r['file'], Cref + np.array([dx, dy]), dx, dy, resp))
    return seg[0]['file'], n, Cref, jobs
if __name__ == '__main__':
    with Pool(4) as pool:
        segres = pool.map(seg_job, segs)
        alljobs, meta = [], {}
        for si, (f0, n, Cref, jobs) in enumerate(segres):
            print('segment', si, f0, 'photos', len(jobs), 'SIFT inliers', n,
                  'max |shift| px %.1f' % max(np.hypot(j[2], j[3]) for j in jobs), flush=True)
            for (f, C, dx, dy, resp) in jobs:
                alljobs.append((f, C)); meta[f] = (si, dx, dy, resp)
            # QA overlay of the segment's first photo
            im = load(f0)
            for w, (x, y) in zip(WELLS, Cref):
                cv2.circle(im, (int(round(x)), int(round(y))), R_IN, (0, 0, 255), 1)
            cv2.imwrite(os.path.join(OUT, 'qa_seg%02d_%s' % (si, f0)), im)
        res = dict(pool.map(measure, alljobs, chunksize=8))
    json.dump({f: dict(zip(WELLS, [list(map(float, p)) for p in C])) for f, C in alljobs}, open(os.path.join(OUT, 'centres.json'), 'w'))
    t = {r['file']: float(r['hours_since_first_plate_photo']) for r in rows}
    with open(os.path.join(OUT, 'wells_by_photo.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['file', 'hours', 'segment', 'dx', 'dy', 'pc_response', 'well', 'L_mean', 'L_std', 'L_p90', 'R', 'G', 'B'])
        for r in rows:
            f = r['file']; si, dx, dy, resp = meta[f]
            for wl, v in zip(WELLS, res[f]):
                w.writerow([f, '%.4f' % t[f], si, '%.2f' % dx, '%.2f' % dy, '%.3f' % resp, wl] + ['%.3f' % x for x in v])
    print('done', len(res))
