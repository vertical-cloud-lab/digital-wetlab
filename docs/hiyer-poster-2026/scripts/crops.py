# Register the 21:51 photo (just after the fill, no wrap) to the 13:51 photo (72 h, wrap off),
# carry the analysis's well grid onto both, and cut full-resolution close-ups of chosen wells.
import json, sys
import numpy as np, cv2
from PIL import Image, ImageOps

before_p, after_p, grid_p, outdir = sys.argv[1:5]

def load(p):
    im = ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    return np.array(im)

B = load(before_p); A = load(after_p)
q = lambda im: cv2.cvtColor(cv2.resize(im, (im.shape[1] // 4, im.shape[0] // 4), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
qb, qa = q(B), q(A)
H_after = np.array(json.load(open(grid_p))['H_plate_to_img'])

def plate(w):
    return 9.0 * 'ABCDEFGH'.index(w[0]), 9.0 * (int(w[1:]) - 1)

# SIFT + ratio test + RANSAC, before -> after (quarter scale), restricted to the plate area in the after photo
sift = cv2.SIFT_create(nfeatures=8000)
corners = cv2.perspectiveTransform(np.array([[(-6, -6), (69, -6), (69, 105), (-6, 105)]], np.float64), H_after)[0]
mask_a = np.zeros_like(qa); cv2.fillConvexPoly(mask_a, corners.astype(np.int32), 255)
ka, da = sift.detectAndCompute(qa, mask_a)
kb, db = sift.detectAndCompute(qb, None)
m = cv2.BFMatcher().knnMatch(db, da, k=2)
good = [x for x, y in m if x.distance < 0.75 * y.distance]
src = np.float32([kb[g.queryIdx].pt for g in good]); dst = np.float32([ka[g.trainIdx].pt for g in good])
H_ba, inl = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
print('matches', len(good), 'inliers', int(inl.sum()))
H_before = np.linalg.inv(H_ba) @ H_after   # plate -> before (quarter scale)

# The 21:51 photo shows the plate from a different spot, and SIFT on a grid of identical wells locks on
# two rows off (the overlay put the white control G8 under the label E8). Shift the grid back by two rows.
BEFORE_ROW_SHIFT = -2

def centre(H, w, shift=0):
    x, y = plate(w)
    return cv2.perspectiveTransform(np.array([[(x + 9.0 * shift, y)]], np.float64), H)[0][0] * 4  # full resolution

R = 118
def tile(im, c, size=480):
    x, y = int(round(c[0])), int(round(c[1]))
    t = im[y - R:y + R, x - R:x + R]
    return Image.fromarray(t).resize((size, size), Image.LANCZOS)

wells = sys.argv[5].split(',')
out = {}
for w in wells:
    cb, ca = centre(H_before, w, BEFORE_ROW_SHIFT), centre(H_after, w)
    tile(B, cb).save(f'{outdir}/well_{w}_before.png')
    tile(A, ca).save(f'{outdir}/well_{w}_after.png')
    out[w] = {'before_px': cb.round(1).tolist(), 'after_px': ca.round(1).tolist()}
json.dump(out, open(f'{outdir}/well_centres.json', 'w'), indent=1)

# whole after-photo, cropped to the plate, with every well centre for checking
allw = [r + str(c) for c in range(1, 13) for r in 'ABCDEFGH']
chk = A.copy()
for w in allw:
    x, y = centre(H_after, w)
    cv2.circle(chk, (int(x), int(y)), 60, (255, 0, 0), 6)
    cv2.putText(chk, w, (int(x) - 40, int(y) - 70), cv2.FONT_HERSHEY_SIMPLEX, 2.0, (255, 255, 0), 5)
Image.fromarray(chk).resize((A.shape[1] // 4, A.shape[0] // 4)).save(f'{outdir}/check_after_grid.jpg', quality=85)
chk = B.copy()
for w in allw:
    x, y = centre(H_before, w, BEFORE_ROW_SHIFT)
    cv2.circle(chk, (int(x), int(y)), 60, (255, 0, 0), 6)
    cv2.putText(chk, w, (int(x) - 40, int(y) - 70), cv2.FONT_HERSHEY_SIMPLEX, 2.0, (255, 255, 0), 5)
Image.fromarray(chk).resize((B.shape[1] // 4, B.shape[0] // 4)).save(f'{outdir}/check_before_grid.jpg', quality=85)
