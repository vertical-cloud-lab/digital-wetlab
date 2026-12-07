# Poster images: the plate after 72 h (cropped, three wells ringed), logos, the pipe photo, QR codes.
import json, sys, shutil
import numpy as np, cv2, segno
from PIL import Image, ImageOps, ImageDraw, ImageFont

after_p, grid_p, draft_media, pipe_p, out = sys.argv[1:6]
A = np.array(ImageOps.exif_transpose(Image.open(after_p)).convert('RGB'))
H = np.array(json.load(open(grid_p))['H_plate_to_img'])
def px(x, y):
    return cv2.perspectiveTransform(np.array([[(x, y)]], np.float64), H)[0][0] * 4
def well(w):
    return px(9.0 * 'ABCDEFGH'.index(w[0]), 9.0 * (int(w[1:]) - 1))

# crop to the plate (well grid plus a margin)
c = np.array([px(x, y) for x, y in [(-12, -14), (75, -14), (75, 113), (-12, 113)]])
x0, y0 = np.maximum(c.min(0).astype(int), 0); x1, y1 = np.minimum(c.max(0).astype(int), [A.shape[1], A.shape[0]])
im = Image.fromarray(A[y0:y1, x0:x1]); d = ImageDraw.Draw(im)
font = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 210)
for w, col in [('G8', (242, 166, 0)), ('E1', (242, 166, 0)), ('E3', (242, 166, 0))]:
    x, y = well(w) - [x0, y0]
    d.ellipse([x - 160, y - 160, x + 160, y + 160], outline=col, width=34)
    tx = x + 190 if w != 'G8' else x - 560
    d.rounded_rectangle([tx - 20, y - 130, tx + 350, y + 120], radius=30, fill=(0, 46, 93))
    d.text((tx + 12, y - 118), w, font=font, fill=(255, 255, 255))
im.thumbnail((1500, 2000), Image.LANCZOS)
im.save(f'{out}/plate_after_72h.jpg', quality=90)
print('plate crop', im.size)

for src_name, dst in (('image1.png', 'logo_byu_me.png'), ('image2.png', 'logo_hiyer.png')):
    lg = Image.open(f'{draft_media}/{src_name}').convert('RGBA')
    lg.crop(lg.getchannel('A').getbbox()).save(f'{out}/{dst}')
Image.open(pipe_p).convert('RGB').save(f'{out}/pipe_scale_public_domain.jpg', quality=92)

qr = {
 'qr_results': 'https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-results/README.md',
 'qr_sop3d': 'https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/README.md',
 'qr_photos': 'https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-photos/README.md',
 'qr_repo': 'https://github.com/vertical-cloud-lab/digital-wetlab',
}
for k, u in qr.items():
    q = segno.make(u, error='m', micro=False)
    q.save(f'{out}/{k}.png', scale=20, border=2, dark='#002e5d' if k != 'qr_results' else '#000000', light='#ffffff')
    print(k, 'version', q.version, len(u))
json.dump(qr, open(f'{out}/qr_targets.json', 'w'), indent=1)
