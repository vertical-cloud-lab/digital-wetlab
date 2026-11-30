# Fit a plate->image homography for the 11-20 photo (quarter scale) from the well centres the
# 11-20 run read by eye (labelled_zooms.py), then draw all 96 predicted centres.
import cv2, numpy as np, sys, json
src, out_img, out_json = sys.argv[1:4]
v1 = ((1300, 2500, 3100, 3750), 1600, {
     'D6': (100, 230), 'E6': (350, 195), 'F6': (610, 165), 'G6': (870, 150), 'H6': (1145, 130),
     'D5': (110, 490), 'E5': (380, 465), 'F5': (640, 440), 'G5': (900, 420), 'H5': (1185, 385),
     'D4': (150, 760), 'E4': (415, 730), 'F4': (680, 700), 'G4': (945, 680), 'H4': (1225, 650),
     'D3': (180, 1000), 'E3': (445, 985), 'F3': (705, 960), 'G3': (970, 945), 'H3': (1250, 925)})
v2 = ((350, 2450, 2350, 4450), 1500, {
     'A1': (290, 1330), 'B1': (500, 1315), 'C1': (715, 1300), 'D1': (925, 1290), 'E1': (1135, 1280), 'F1': (1355, 1265),
     'A2': (265, 1135), 'B2': (480, 1125), 'C2': (690, 1115), 'D2': (900, 1100), 'E2': (1115, 1090), 'F2': (1335, 1075),
     'A3': (240, 930), 'B3': (450, 920), 'C3': (660, 905), 'D3': (870, 890), 'E3': (1090, 875), 'F3': (1310, 860),
     'A4': (215, 715), 'B4': (425, 700), 'C4': (630, 685), 'D4': (845, 670), 'E4': (1060, 650), 'F4': (1280, 640),
     'A5': (190, 500), 'B5': (400, 485), 'C5': (600, 470), 'D5': (815, 455), 'E5': (1035, 435), 'F5': (1250, 415),
     'A6': (160, 295), 'B6': (370, 275), 'C6': (580, 255), 'D6': (795, 235), 'E6': (1010, 215), 'F6': (1230, 195)})
pts = {}
for (x0, y0, x1, y1), size, wells in (v1, v2):
    s = size / max(x1 - x0, y1 - y0)
    for w, (x, y) in wells.items():
        pts.setdefault(w, []).append(((x0 + x / s) / 4, (y0 + y / s) / 4))
def plate(w):
    return 9.0 * 'ABCDEFGH'.index(w[0]), 9.0 * (int(w[1:]) - 1)
P = np.array([plate(w) for w in pts], np.float64)
I = np.array([np.mean(v, axis=0) for v in pts.values()], np.float64)
H, _ = cv2.findHomography(P, I, 0)
res = cv2.perspectiveTransform(P[None], H)[0] - I
print('fit rms px (quarter scale):', np.sqrt((res ** 2).sum(1).mean()).round(2))
im = cv2.imread(src)
allw = [r + str(c) for c in range(1, 13) for r in 'ABCDEFGH']
C = cv2.perspectiveTransform(np.array([plate(w) for w in allw], np.float64)[None], H)[0]
for w, (x, y) in zip(allw, C):
    cv2.circle(im, (int(round(x)), int(round(y))), 14, (0, 0, 255), 1)
    cv2.putText(im, w, (int(x) - 12, int(y) - 16), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 255), 1)
cv2.imwrite(out_img, im)
json.dump({'H_plate_to_img': H.tolist()}, open(out_json, 'w'))
