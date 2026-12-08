# Builds the HIYER poster (26.7 x 20 in) in the "better poster" layout: sidebar, central takeaway, figure column.
# Plain-language version for a general audience (issue 99, 2026-12-08): no "scale", "supersaturated" or "wells",
# bigger type, key words in bold. Every text box is a native PowerPoint text box and the dot chart is drawn from
# native circles, so all of it can be edited in PowerPoint.
# usage: python build_poster.py <assets dir> <out.pptx>
import csv, re, statistics, sys
from PIL import ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

A, OUT = sys.argv[1], sys.argv[2]
NAVY, ROYAL, INK, GREY, PALE, GOLD, WHITE, ORANGE, RING = (RGBColor.from_string(h) for h in
    ('002E5D', '0062B8', '191919', '55606E', 'BCD4EE', 'F2A600', 'FFFFFF', 'D9581E', '7A828C'))
FONT = 'Arial'
I = Inches

# ---------------------------------------------------------------- the numbers behind the chart and the bullets
# Same rules as PR 84's plate A analysis: a cup "showed mineral" if its whiteness in the final photo (88 h, cover off) is
# more than 2 SD above the 25 clear cups; "glare" = the 12 cups the plate A README says reflections hide.
rows = list(csv.DictReader(open(f'{A}/plate_a_wells.csv')))
f = lambda r, k: float(r[k])
GLARE = {'C2', 'G2', 'C4', 'B5', 'B10', 'F12', 'D12', 'B12', 'A6', 'F11', 'C12', 'H12'}
clear = [f(r, 'whiteness_end_no_wrap') for r in rows
         if r['role'] in ('NaCl blank', 'water blank', 'barium only', 'sulfate only')
         or (r['role'].startswith('pair') and f(r, 'si_barite_pitzer_25C') < 0)]
THRESH = 2 * statistics.pstdev(clear)
mixes = [r for r in rows if (r['role'].startswith('pair') or r['role'] == 'positive control')
         and f(r, 'si_barite_pitzer_25C') > 0 and r['well'] not in GLARE]
lots = [f(r, 'whiteness_end_no_wrap') > THRESH for r in mixes if f(r, 'baso4_can_form_ug_at_250uL') >= 110]
tiny = [f(r, 'whiteness_end_no_wrap') > THRESH for r in mixes if f(r, 'baso4_can_form_ug_at_250uL') <= 12]
assert (sum(lots), len(lots), sum(tiny), len(tiny)) == (11, 11, 1, 36), (sum(lots), len(lots), sum(tiny), len(tiny))

# ---------------------------------------------------------------- slide and helpers
prs = Presentation()
prs.slide_width, prs.slide_height = Emu(24414163), Emu(18288000)   # 26.7 x 20 in, set by the class
s = prs.slides.add_slide(prs.slide_layouts[6])

LIB = '/usr/share/fonts/truetype/liberation/LiberationSans-{}.ttf'   # same metrics as Arial
_F = {b: ImageFont.truetype(LIB.format('Bold' if b else 'Regular'), 1000) for b in (False, True)}

def md(t):
    """'plain **bold** plain' -> [(text, bold)]; a newline becomes a line break."""
    out = []
    for k, line in enumerate(t.split('\n')):
        if k:
            out.append(('\n', None))
        out += [(p, i % 2 == 1) for i, p in enumerate(line.split('**')) if p]
    return out

def width(t, pt, bold):
    return _F[bool(bold)].getlength(t) * pt / 72000

def lines(runs, pt, w):
    """Greedy word wrap, as PowerPoint does it, to count the lines a paragraph takes in a box w inches wide."""
    n, x, gap = 1, 0.0, 0.0
    for t, b in runs:
        if t == '\n':
            n, x, gap = n + 1, 0.0, 0.0
            continue
        for tok in re.split(r'(\s+)', t):
            if not tok:
                continue
            if tok.isspace():
                gap += width(tok, pt, b)
                continue
            ww = width(tok, pt, b)
            if x > 0 and x + gap + ww > w:
                n, x = n + 1, ww
            else:
                x += gap + ww
            gap = 0.0
    return n

def height(paras, size, w, line=1.0, after=0, bullet=None):
    """Inches a list of paragraphs takes. 1.2 x the font size per line is PowerPoint's single spacing for Arial."""
    tw = w - (bullet or 0)
    return sum(lines(md(p) if isinstance(p, str) else p, size, tw) * size * 1.2 * line / 72 + after / 72
               for p in paras)

def rect(x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, name=None, line=None, lw=None):
    r = s.shapes.add_shape(shape, I(x), I(y), I(w), I(h))
    if fill is None:
        r.fill.background()
    else:
        r.fill.solid(); r.fill.fore_color.rgb = fill
    if line is None:
        r.line.fill.background()
    else:
        r.line.color.rgb = line; r.line.width = Pt(lw)
    r.shadow.inherit = False
    st = r._element.find(qn('p:style'))      # drop the theme style, so no renderer adds its shadow
    if st is not None:
        r._element.remove(st)
    if name: r.name = name
    return r

def pic(path, x, y, w=None, h=None, name=None):
    p = s.shapes.add_picture(path, I(x), I(y), I(w) if w else None, I(h) if h else None)
    if name: p.name = name
    return p

def text(x, y, w, h, paras, size=24, color=INK, bold_color=None, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         line=1.0, after=0, bullet=None, name=None):
    """paras: list of paragraphs, each a 'plain **bold**' string or a list of (text, bold) runs."""
    tb = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
    if name: tb.name = name
    tf = tb.text_frame; tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = line; p.space_after = Pt(after)
        for t, b in (md(para) if isinstance(para, str) else para):
            if t == '\n':
                p.add_line_break(); continue
            r = p.add_run(); r.text = t
            ft = r.font; ft.name = FONT; ft.size = Pt(size); ft.bold = b
            ft.color.rgb = bold_color if (b and bold_color is not None) else color
        if bullet:
            pPr = p._p.get_or_add_pPr()
            pPr.set('marL', str(I(bullet))); pPr.set('indent', str(-I(bullet)))
            c = etree.SubElement(pPr, qn('a:buClr')); etree.SubElement(c, qn('a:srgbClr')).set('val', '0062B8')
            etree.SubElement(pPr, qn('a:buFont')).set('typeface', FONT)
            etree.SubElement(pPr, qn('a:buChar')).set('char', '•')
    return tb

def fit(paras, size, w, **k):
    """A text box exactly as tall as its text needs, so the next item can sit right under it."""
    return height(paras, size, w, line=k.get('line', 1.0), after=k.get('after', 0), bullet=k.get('bullet'))

# ---------------------------------------------------------------- left sidebar (white)
SX, SW = 0.55, 6.35
y = 0.45
title = ['**When Can a Camera See Mineral Buildup?**']
h = fit(title, 44, SW, line=0.92); text(SX, y, SW, h, title, size=44, color=NAVY, line=0.92, name='Title'); y += h + 0.12
sub = ['**Filming a pipe-clogging mineral as it forms in tiny cups**']
h = fit(sub, 25, SW, line=0.95); text(SX, y, SW, h, sub, size=25, color=ROYAL, line=0.95, name='Subtitle'); y += h + 0.18
auth = ['Michael C. Williams, Timothy Commins,\nSterling G. Baird', 'Mechanical Engineering, Brigham Young University']
h = fit(auth, 19, SW, after=4); text(SX, y, SW, h, auth, size=19, color=GREY, after=4, name='Authors'); y += h + 0.25

BODY, HEAD = 25, 28
def section(y, head, bullets, name):
    text(SX, y, SW, 0.5, [f'**{head}**'], size=HEAD, color=NAVY, name=name + ' heading')
    y += 0.52
    h = fit(bullets, BODY, SW, line=0.95, after=7, bullet=0.3)
    text(SX, y, SW, h, bullets, size=BODY, bold_color=NAVY, line=0.95, after=7, bullet=0.3, name=name)
    return y + h + 0.22

y = section(y, 'THE PROBLEM', [
    'Water can only hold so much **dissolved mineral**',
    "Past that limit it's **overloaded**: **solid mineral** can form",
    'Mineral **buildup clogs pipes**, costing oil and gas about **$1.4B a year**¹'], 'Problem')
y = section(y, 'WHAT WE DID', [
    'Filled **84 tiny cups** by hand, most with salts that form **barium sulfate**',
    'A **phone** took **1,381 photos** over almost **4 days**',
    'A chemistry program predicted **how much mineral** each cup could make'], 'Methods')
y = section(y, 'WHAT WE FOUND', [
    '**Enough mineral** had to form for the camera to see it',
    'Photos caught **faint mineral** that we **missed by eye**',
    '**Fog** on the plastic cover can **look like mineral**'], 'Results')
y = section(y, 'NEXT STEPS', [
    'Find the **smallest amount** of mineral the camera can see',
    'Fill the cups with the **lab robot**; film from **straight above**',
    'Test **hotter water** (like deep underground) and **other minerals**'], 'Next steps')
SIDEBAR_END = y
print('sidebar text ends at', round(y, 2), 'in (logo band starts at 18.15)')

rect(0, 18.15, 7.3, 1.85, NAVY, name='Logo band')
pic(f'{A}/logo_byu_me.png', 0.75, 18.42, h=1.3, name='BYU Mechanical Engineering logo')
pic(f'{A}/logo_hiyer.png', 3.95, 18.58, h=1.0, name='HIYER logo')

# ---------------------------------------------------------------- centre panel (navy): the one takeaway
CX0, CW = 7.3, 11.9
rect(CX0, 0, CW, 20, NAVY, name='Centre panel')
MX, MW = CX0 + 0.5, CW - 1.0
y = 0.95
head = ['The camera only saw\n**mineral buildup** in cups\nthat could make\n**enough** of it.']   # breaks set by hand
h = fit(head, 70, MW, line=0.96)
text(MX, y, MW, h, head, size=70, color=WHITE, line=0.96, name='Main finding'); y += h + 0.3
sub = [f'**{len(tiny) - sum(tiny)} of {len(tiny)}** cups that could make only a **tiny amount** **looked clear**, '
       'even though chemistry said mineral **could** form.']
h = fit(sub, 36, MW, line=1.0)
text(MX, y, MW, h, sub, size=36, color=PALE, bold_color=WHITE, line=1.0, name='What it means'); y += h + 0.5

T, G, PG = 1.72, 0.08, 0.27               # tile, gap inside a pair, gap between pairs
PW = 2 * T + G
x0 = MX + (MW - (3 * PW + 2 * PG)) / 2
cups = [('G8', 'A lot', '1,160 µg could form', 'white right away'),
        ('E1', 'Some', '227 µg could form', 'specks by the end'),
        ('E3', 'A tiny amount', '12 µg could form', 'clear at the end')]
ty = y
for i, (w, amount, ug, verdict) in enumerate(cups):
    x = x0 + i * (PW + PG)
    text(x, ty, PW, 0.5, [[(amount, True), (f'  ({w})', False)]], size=26, color=WHITE, align=PP_ALIGN.CENTER,
         name=f'{w} amount')
    text(x, ty + 0.52, PW, 0.36, [ug], size=20, color=PALE, align=PP_ALIGN.CENTER, name=f'{w} could form')
    for j, (k, lab) in enumerate((('before', 'start'), ('after', 'end'))):
        pic(f'{A}/well_{w}_{k}.png', x + j * (T + G), ty + 0.98, T, T, name=f'{w} {lab}')
        text(x + j * (T + G), ty + 1.02 + T, T, 0.34, [lab], size=19, color=PALE, align=PP_ALIGN.CENTER,
             name=f'{w} {lab} label')
    text(x, ty + 1.44 + T, PW, 0.46, [f'**{verdict}**'], size=26, color=GOLD, align=PP_ALIGN.CENTER,
         name=f'{w} verdict')
y = ty + 2.05 + T
cap = ['Cups E1 and E3 were both **overloaded**, but E1 could make **19×\u00a0more** mineral. '
       'The camera saw mineral **only in E1**.']
h = fit(cap, 26, MW, line=1.0)
text(MX, y, MW, h, cap, size=26, color=PALE, bold_color=WHITE, align=PP_ALIGN.CENTER, name='Close-up caption')
y += h + 0.15
key = ['µg: a millionth of a gram. 110 µg is about one grain of table salt.',
       'The bright white dashes in the photos are reflections of the room lights.']
h = fit(key, 20, MW, after=2)
text(MX, y, MW, h, key, size=20, color=PALE, align=PP_ALIGN.CENTER, after=2, name='Key to the close-ups')
y += h

QS = 3.7
qx, qy = CX0 + (CW - QS) / 2, max(y + 0.45, 12.9)
rect(qx, qy, QS, QS, WHITE, name='QR backing')
pic(f'{A}/qr_results.png', qx + 0.15, qy + 0.15, QS - 0.3, QS - 0.3, name='QR: full results')
qc = ['**Scan for the full results:**\nevery cup, every photo, and the code']
text(MX, qy + QS + 0.22, MW, fit(qc, 26, MW), qc, size=26, color=WHITE, align=PP_ALIGN.CENTER, name='QR caption')
print('centre: close-ups end at', round(ty + 1.9 + T, 2), 'caption ends at', round(y, 2),
      'QR caption ends at', round(qy + QS + 0.22 + fit(qc, 26, MW), 2))

# ---------------------------------------------------------------- right column (white): the evidence
RX, RW = 19.7, 6.55
def label(y, t, name):
    text(RX, y, RW, 0.45, [f'**{t}**'], size=24, color=NAVY, name=name)

label(0.45, 'WHY IT MATTERS', 'Why heading')
pic(f'{A}/pipe_scale_public_domain.jpg', RX, 0.98, w=3.05, name='Pipe photo')
text(RX + 3.3, 0.92, RW - 3.3, 1.12, ['**$1.4B**'], size=66, color=NAVY, name='Cost number')
cost = ['**a year:** what mineral buildup costs the oil and gas industry¹']
text(RX + 3.3, 2.05, RW - 3.3, fit(cost, 21, RW - 3.3), cost, size=21, name='Cost text')
text(RX, 3.72, RW, 0.4, ['Mineral buildup inside a pipe. Photo: A. Yu. Lebedev, public domain (Wikimedia Commons)'],
     size=11.5, color=GREY, name='Pipe photo credit')

label(4.35, 'OUR TEST PLATE AT THE END', 'Plate heading')
pp = pic(f'{A}/plate_after_72h.jpg', RX, 4.88, h=4.25, name='Plate photo')
# Bigger cup tags over the small ones prep_assets.py drew into the photo. Pixel boxes of those tags, found by their
# navy colour in plate_after_72h.jpg (1462 x 2000 px): G8 sits left of its ring, E3 and E1 right of theirs.
PS = 4.25 / 2000                          # inches per photo pixel
for w, (px0, px1, pyc), ring_side in (('G8', (747, 916, 844.5), 'right'), ('E3', (894, 1064, 1541.5), 'left'),
                                     ('E1', (925, 1094, 1799.0), 'left')):
    bw, bh = 0.58, 0.4
    bx = RX + (px1 * PS - bw if ring_side == 'right' else px0 * PS)
    by = 4.88 + pyc * PS - bh / 2
    rect(bx, by, bw, bh, NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, name=f'Plate tag {w}')
    text(bx, by, bw, bh, [f'**{w}**'], size=20, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
         name=f'Plate tag {w} text')
nx = RX + pp.width / 914400 + 0.25
notes = ['**96 tiny cups**, 84 used', '**A few drops** in each', '**Bright white:** cups that could make the most',
         '**Rings:** the three close-ups']
text(nx, 4.95, RX + RW - nx, 4.2, notes, size=21, bold_color=NAVY, after=10, bullet=0.25, name='Plate notes')

# Dot chart: one dot per readable cup. Filled = the camera saw mineral in the final photo; hollow = looked clear.
label(9.32, 'WHAT THE CAMERA SAW', 'Chart heading')
D, P = 0.31, 0.395                        # dot diameter, dot pitch (12 dots a row)
def dot(x, y, seen, name):
    return rect(x, y, D, D, ORANGE if seen else WHITE, shape=MSO_SHAPE.OVAL, name=name,
                line=None if seen else RING, lw=None if seen else 2.0)
ly = 9.84
dot(RX, ly + 0.04, True, 'Legend: camera saw mineral')
text(RX + 0.42, ly, 2.7, 0.38, ['camera saw mineral'], size=19, name='Legend label: camera saw mineral')
dot(RX + 3.25, ly + 0.04, False, 'Legend: looked clear')
text(RX + 3.67, ly, 2.4, 0.38, ['looked clear'], size=19, name='Legend label: looked clear')

def dots_row(y, head, flags, frac, name):
    text(RX, y, RW, 0.4, [head], size=21, bold_color=NAVY, name=f'{name} label')
    y += 0.48
    for k, seen in enumerate(sorted(flags, reverse=True)):
        dot(RX + (k % 12) * P, y + (k // 12) * P, seen, f'{name} cup {k + 1}')
    nrow = (len(flags) + 11) // 12
    cx, cw = RX + 12 * P + 0.1, RW - 12 * P - 0.1        # the count, top-aligned with the dots, "seen" under it
    text(cx, y - 0.1, cw, 0.5, [f'**{frac}**'], size=30, color=NAVY, align=PP_ALIGN.RIGHT, name=f'{name} count')
    text(cx, y + 0.38, cw, 0.36, ['seen'], size=22, color=NAVY, align=PP_ALIGN.RIGHT, name=f'{name} count, seen')
    return max(y + nrow * P, y + 0.74) + 0.1

y = dots_row(10.4, 'Could make **enough** (110 µg or more)', lots, f'{sum(lots)} of {len(lots)}', 'Lots')
y = dots_row(y + 0.08, 'Could make only a **tiny amount** (12 µg or less)', tiny, f'{sum(tiny)} of {len(tiny)}', 'Tiny')
cc = ['One dot per cup; every cup shown was overloaded. No cup fell between 12 and 110 µg. '
      'Not shown: 12 cups hidden by glare, and 25 that could form no mineral (none showed any).']
text(RX, y + 0.05, RW, fit(cc, 17, RW), cc, size=17, color=GREY, name='Chart caption')
CHART_END = y + 0.05 + fit(cc, 17, RW)

label(14.85, 'MORE ONLINE', 'More heading')
qrs = [('qr_sop3d', '**How we did it**\n3-D animation'), ('qr_photos', '**All 1,381**\nplate photos'),
       ('qr_repo', '**Code and data**')]
QW = 1.55
for i, (k, t) in enumerate(qrs):
    x = RX + i * ((RW - QW) / 2)
    pic(f'{A}/{k}.png', x, 15.36, QW, QW, name=f'QR: {t.splitlines()[0].strip("*")}')
    text(x - 0.35, 16.99, QW + 0.7, 0.7, [t], size=17, align=PP_ALIGN.CENTER,
         name=f'{t.splitlines()[0].strip("*")} label')

refs = ['¹ A. Hamza et al., Energy & Fuels 35, 14401–14421 (2021), doi:10.1021/acs.energyfuels.1c02177',
        'Overloaded: saturation index above 0. Amount that could form: PHREEQC (pitzer.dat, 25\u00a0°C) for a 250\u00a0µL cup. '
        'Camera saw mineral: whiteness (CIE L*) more than 2\u00a0SD above clear cups in the final photo (88\u00a0h, cover off).',
        'Part of the High Impact BYU Experiential Research (HIYER) program, BYU Mechanical Engineering.']
text(RX, 17.92, RW, fit(refs, 12, RW, after=3), refs, size=12, color=GREY, after=3,
     name='References and acknowledgements')
print('right: chart ends at', round(CHART_END, 2), '(MORE ONLINE at 14.85); refs end at',
      round(17.92 + fit(refs, 12, RW, after=3), 2))

prs.save(OUT)
print('saved', OUT, '| threshold', round(THRESH, 2), 'L* | lots', sum(lots), '/', len(lots), '| tiny', sum(tiny), '/', len(tiny))
