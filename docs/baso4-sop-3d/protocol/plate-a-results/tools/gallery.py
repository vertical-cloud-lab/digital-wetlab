"""Before/after close-ups (both without the wrap): 21:51 on 11-16 and 13:51 on 11-20. No EXIF in the output."""
import cv2, json, csv, sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
PHOTOS, CENT, COMP, TABLE, OUT = sys.argv[1:6]
C = json.load(open(CENT)); comp = {r['well']: r for r in csv.DictReader(open(COMP))}
tab = {r['well']: r for r in csv.DictReader(open(TABLE))}
INI, FIN = '20261116_215131.jpg', '20261120_135140.jpg'
ims = {f: cv2.cvtColor(cv2.imread(os.path.join(PHOTOS, f)), cv2.COLOR_BGR2RGB) for f in (INI, FIN)}
groups = [('20 mM of both (controls)', ['D5', 'C7', 'G8', 'A9']),
          ('2–4 mM of both, 1 M NaCl', ['E1', 'F4', 'G5', 'E4', 'D6', 'D11', 'G2', 'B5', 'C4', 'B10', 'C2', 'F12']),
          ('2–4 mM of both, no NaCl', ['A6', 'E5', 'B12', 'D12']),
          ('for comparison', ['H2', 'F1', 'B9', 'A7'])]
T, R = 150, 100                       # tile px, crop half-size at full resolution
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
def tile(f, w):
    x, y = (np.array(C[f][w]) * 4).round().astype(int)
    c = ims[f][y - R:y + R, x - R:x + R]
    return Image.fromarray(c).resize((T, T), Image.LANCZOS)
cols = 4; cellw = 2 * T + 18; cellh = T + 40
rows = []
for name, ws in groups:
    for i in range(0, len(ws), cols): rows.append((name if i == 0 else None, ws[i:i + cols]))
H = sum(cellh + (26 if n else 0) for n, _ in rows) + 40
img = Image.new('RGB', (cols * cellw + 20, H), 'white'); dr = ImageDraw.Draw(img)
dr.text((10, 8), 'Each pair: left 11-16 21:51 (just after the fill), right 11-20 13:51 (after the run). Both without the wrap.', font=F, fill=(60, 60, 60))
y = 34
for name, ws in rows:
    if name: dr.text((10, y), name, font=FB, fill=(25, 25, 25)); y += 26
    for j, w in enumerate(ws):
        x = 10 + j * cellw
        img.paste(tile(INI, w), (x, y)); img.paste(tile(FIN, w), (x + T + 4, y))
        c = comp[w]
        if float(c['ba_mM']) and float(c['so4_mM']): what = '%s Ba + %s SO4' % (c['ba_mM'], c['so4_mM'])
        else: what = c['role']
        dr.text((x, y + T + 3), '%s  %s%s' % (w, what, '' if c['nacl_M'] == '1' else ', no NaCl'), font=F, fill=(25, 25, 25))
        dr.text((x, y + T + 19), 'whiteness at the end: %s' % tab[w]['whiteness_end_no_wrap'], font=F, fill=(100, 100, 100))
    y += cellh
img.save(OUT, quality=88, optimize=True)
print(OUT, img.size, os.path.getsize(OUT))
