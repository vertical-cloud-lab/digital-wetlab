"""Plate A: drops on the wrap at 4.7 h, 15 h and 72 h, with the wells without NaCl ringed.
Each photo is registered to the 11-20 photo (SIFT + RANSAC homography, as in plate-a-results/tools/reg.py),
and the 11-20 photo's well grid (tools/final_photo_grid.json) is carried back into it."""
import csv, json, sys, os, cv2, numpy as np
PH, GRID, COMP, OUT = sys.argv[1:5]
comp = {r['well']: r for r in csv.DictReader(open(COMP))}
WELLS = [r + str(c) for c in range(1, 13) for r in 'ABCDEFGH']
PL = np.array([[9.0 * 'ABCDEFGH'.index(w[0]), 9.0 * (int(w[1:]) - 1)] for w in WELLS])
load = lambda f: cv2.imread(os.path.join(PH, f), cv2.IMREAD_REDUCED_COLOR_4)
fin = load('20261120_135140.jpg')
Cf = cv2.perspectiveTransform(PL[None], np.array(json.load(open(GRID))['H_plate_to_img']))[0]
mask = np.zeros(fin.shape[:2], np.uint8)
cv2.fillConvexPoly(mask, cv2.convexHull(Cf.astype(np.float32)).astype(np.int32), 255)
mask = cv2.dilate(mask, np.ones((61, 61), np.uint8))
sift = cv2.SIFT_create(nfeatures=6000)
def gray(im): return cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
kb, db = sift.detectAndCompute(gray(fin), mask)
def centres(im):
    ka, da = sift.detectAndCompute(gray(im), None)
    m = cv2.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=64)).knnMatch(da, db, k=2)
    good = [p[0] for p in m if len(p) == 2 and p[0].distance < 0.75 * p[1].distance]
    A = np.float32([ka[g.queryIdx].pt for g in good]); B = np.float32([kb[g.trainIdx].pt for g in good])
    H, inl = cv2.findHomography(A, B, cv2.RANSAC, 3.0, maxIters=5000, confidence=0.999)
    return cv2.perspectiveTransform(Cf[None], np.linalg.inv(H))[0], int(inl.sum()), len(good)
SHOTS = [('20261117_022931.jpg', '11-17 02:29, 4.7 h'), ('20261117_130531.jpg', '11-17 13:05, 15 h'), ('20261119_221331.jpg', '11-19 22:13, 72 h')]
ORANGE = (48, 114, 244)   # BGR of #f47230
panels = []
pitch = np.median(np.hypot(*(Cf[8] - Cf[0])))   # A1 -> A2 distance, px
r_ring = int(round(0.42 * pitch))
for f, title in SHOTS:
    im = load(f); C, n, ng = centres(im)
    print(f, 'SIFT inliers', n, 'of', ng, 'ring radius', r_ring)
    qa = im.copy()
    for w, (x, y) in zip(WELLS, C):
        cv2.circle(qa, (int(round(x)), int(round(y))), 3, (0, 0, 255), -1)
    cv2.imwrite(os.path.join(OUT, 'qa_' + f), qa)
    for w, (x, y) in zip(WELLS, C):
        if w in comp and comp[w]['nacl_M'] != '1':
            cv2.circle(im, (int(round(x)), int(round(y))), r_ring, ORANGE, 2, cv2.LINE_AA)
    # row letters under column 1, column numbers left of row A (white with a dark outline)
    labs = []
    for w, (x, y) in zip(WELLS, C):
        if w[1:] == '1': labs.append((w[0], x, y + 1.25 * pitch))
        if w[0] == 'A' and w[1:] in ('1', '3', '6', '9', '12'): labs.append((w[1:], x - 1.1 * pitch, y))
    for t, x, y in labs:
        (tw, th), _ = cv2.getTextSize(t, cv2.FONT_HERSHEY_SIMPLEX, 0.65, 2)
        org = (int(max(x - tw / 2, 4)), int(y + th / 2))
        cv2.putText(im, t, org, cv2.FONT_HERSHEY_SIMPLEX, 0.65, (20, 20, 20), 5, cv2.LINE_AA)
        cv2.putText(im, t, org, cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2, cv2.LINE_AA)
    P = np.vstack([C, [[max(x, 0), y] for _, x, y in labs]])
    # crop to the plate, with a margin
    x0, y0 = np.floor(P.min(0) - 0.8 * pitch).astype(int); x1, y1 = np.ceil(P.max(0) + 0.8 * pitch).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, im.shape[1]), min(y1, im.shape[0])
    crop = im[y0:y1, x0:x1]
    bar = np.full((44, crop.shape[1], 3), 255, np.uint8)
    cv2.putText(bar, title, (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (25, 25, 25), 2, cv2.LINE_AA)
    panels.append(np.vstack([bar, crop]))
h = max(p.shape[0] for p in panels)
panels = [np.vstack([p, np.full((h - p.shape[0], p.shape[1], 3), 255, np.uint8)]) for p in panels]
gap = np.full((h, 12, 3), 255, np.uint8)
fig = np.hstack([panels[0], gap, panels[1], gap, panels[2]])
cv2.imwrite(os.path.join(OUT, 'drops_on_wrap_no_nacl.jpg'), fig, [cv2.IMWRITE_JPEG_QUALITY, 88])
print('figure', fig.shape)
