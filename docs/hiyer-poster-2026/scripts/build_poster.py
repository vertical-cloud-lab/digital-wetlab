# Builds the HIYER poster (26.7 x 20 in) in the "better poster" layout: sidebar, central takeaway, figure column.
# Every text box is a native PowerPoint text box, so all of it can be edited in PowerPoint.
import sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

A, OUT = sys.argv[1], sys.argv[2]          # assets dir, output .pptx
NAVY, ROYAL, INK, GREY, PALE, GOLD, WHITE = (RGBColor.from_string(h) for h in
    ('002E5D', '0062B8', '191919', '55606E', 'BCD4EE', 'F2A600', 'FFFFFF'))
FONT = 'Arial'

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(24414163), Emu(18288000)   # 26.7 x 20 in, same as the draft
s = prs.slides.add_slide(prs.slide_layouts[6])
I = Inches

def rect(x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, name=None):
    r = s.shapes.add_shape(shape, I(x), I(y), I(w), I(h))
    r.fill.solid(); r.fill.fore_color.rgb = fill; r.line.fill.background(); r.shadow.inherit = False
    if name: r.name = name
    return r

def pic(path, x, y, w=None, h=None, name=None):
    p = s.shapes.add_picture(path, I(x), I(y), I(w) if w else None, I(h) if h else None)
    if name: p.name = name
    return p

def text(x, y, w, h, paras, size=20, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         line=1.0, after=0, bullet=None, name=None):
    """paras: list of paragraphs; each is a str or a list of (text, bold) runs."""
    tb = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
    if name: tb.name = name
    tf = tb.text_frame; tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = line; p.space_after = Pt(after)
        runs = [(para, False)] if isinstance(para, str) else para
        for t, b in runs:
            if t == '\n':
                p.add_line_break(); continue
            r = p.add_run(); r.text = t
            f = r.font; f.name = FONT; f.size = Pt(size); f.bold = b; f.color.rgb = color
        if bullet:
            pPr = p._p.get_or_add_pPr()
            pPr.set('marL', str(I(bullet))); pPr.set('indent', str(-I(bullet)))
            c = etree.SubElement(pPr, qn('a:buClr')); etree.SubElement(c, qn('a:srgbClr')).set('val', '0062B8')
            etree.SubElement(pPr, qn('a:buFont')).set('typeface', FONT)
            etree.SubElement(pPr, qn('a:buChar')).set('char', '•')
    return tb

# ---------------------------------------------------------------- left sidebar (white)
SX, SW = 0.55, 6.25
text(SX, 0.5, SW, 1.35, [[('When Does Scale', True), ('\n', None), ('Become Visible?', True)]],
     size=40, color=NAVY, line=0.95, name='Title')
text(SX, 1.85, SW, 0.85, [[('Imaging Barium Sulfate', True), ('\n', None), ('in a 96-Well Plate', True)]],
     size=25, color=ROYAL, line=0.95, name='Subtitle')
text(SX, 2.9, SW, 1.5, [[('Michael C. Williams, Timothy Commins,', False), ('\n', None), ('Sterling G. Baird', False)],
                         [('Department of Mechanical Engineering,', False), ('\n', None), ('Brigham Young University', False)]],
     size=19, color=GREY, after=6, name='Authors')

def section(y, h, head, bullets, name):
    text(SX, y, SW, 0.45, [[(head, True)]], size=24, color=NAVY, name=name + ' heading')
    text(SX, y + 0.5, SW, h - 0.5, bullets, size=20, after=9, line=0.98, bullet=0.28, name=name)

section(4.5, 2.95, 'INTRO', [
    'Mineral scale clogs oil and gas wells and pipelines, costing about $1.4B a year¹',
    'The saturation index (SI) says if scale can form, but not when',
    'Goal: watch many brines at once and catch scale as it forms'], 'Intro')
section(7.5, 3.25, 'METHODS', [
    '84 wells: barium chloride + sodium sulfate (0.02–20 mM) and blanks',
    'Filled by hand; a phone photographed the plate every 2 min over 72 h (1,381 photos)',
    "Each well's whiteness measured in every photo; PHREEQC gave its SI and the barium sulfate it can form"], 'Methods')
section(10.8, 3.65, 'RESULTS', [
    'A deposit in 11 of 11 readable wells that could form ≥ 110 µg, but 1 of 36 at ≤ 12 µg',
    'Same SI, different result: E1 turned grey, E3 stayed clear',
    'The faint 2–4 mM deposits were missed by eye but caught in photos',
    'Fog on the plastic cover looked like scale; blank wells exposed it'], 'Results')
section(14.5, 3.1, 'NEXT STEPS', [
    "Measure the camera's detection limit (now between 12 and 110 µg a well)",
    'Adhesive seal, camera straight down; fill with the OT-2 and time each well',
    'Then heat to 40–80 °C and move on to lead and iron sulfides'], 'Next steps')

rect(0, 17.95, 7.3, 2.05, NAVY, name='Logo band')
pic(f'{A}/logo_byu_me.png', 0.75, 18.3, h=1.4, name='BYU Mechanical Engineering logo')
pic(f'{A}/logo_hiyer.png', 3.95, 18.45, h=1.1, name='HIYER logo')

# ---------------------------------------------------------------- centre panel (navy): the one takeaway
CX0, CW = 7.3, 11.9
rect(CX0, 0, CW, 20, NAVY, name='Centre panel')
MX, MW = CX0 + 0.45, CW - 0.9
text(MX + 0.15, 1.2, MW - 0.15, 4.0, [[('Visible scale followed', False), ('\n', None), ('how much could form', True),
                         (',', False), ('\n', None), ('not ', False), ('how supersaturated', True), ('\n', None),
                         ('the well was.', False)]],
     size=58, color=WHITE, line=0.98, name='Main finding')
text(MX + 0.15, 5.4, MW - 0.15, 1.0, [[('Time-lapse photos also caught faint deposits ', False), ('we missed by eye', True),
                         ('.', False)]],
     size=30, color=PALE, line=1.0, name='Second finding')

T, G, PG = 1.72, 0.08, 0.25              # tile, gap inside a pair, gap between pairs
PW = 2 * T + G
x0 = MX + (MW - (3 * PW + 2 * PG)) / 2
wells = [('G8', '20 mM control', 'SI 4.5 · can make 1,160 µg', 'white at once'),
         ('E1', '4 + 4 mM', 'SI 3.2 · can make 227 µg', 'grey deposit by 72 h'),
         ('E3', '0.2 + 2 mM', 'SI 3.2 · can make 12 µg', 'stays clear')]
ty = 7.45
for i, (w, head, sub, verdict) in enumerate(wells):
    x = x0 + i * (PW + PG)
    text(x, ty, PW, 0.42, [[(f'{head}  ', True), (f'({w})', False)]], size=21, color=WHITE,
         align=PP_ALIGN.CENTER, name=f'{w} label')
    text(x, ty + 0.44, PW, 0.34, [sub], size=16, color=PALE, align=PP_ALIGN.CENTER, name=f'{w} SI and mass')
    for j, (k, lab) in enumerate((('before', '0 h'), ('after', '72 h'))):
        pic(f'{A}/well_{w}_{k}.png', x + j * (T + G), ty + 0.86, T, T, name=f'{w} {lab}')
        text(x + j * (T + G), ty + 0.9 + T, T, 0.32, [lab], size=15, color=PALE, align=PP_ALIGN.CENTER,
             name=f'{w} {lab} label')
    text(x, ty + 1.3 + T, PW, 0.42, [[(verdict, True)]], size=20, color=GOLD, align=PP_ALIGN.CENTER,
         name=f'{w} verdict')
text(MX, ty + 1.85 + T, MW, 0.75, ['E1 and E3 are equally supersaturated, but E1 can form 19 times as much barium sulfate. '
                                   'Close-ups from the first and last photos taken without the cover.'],
     size=17, color=PALE, align=PP_ALIGN.CENTER, name='Close-up caption')

QS = 3.9
qx, qy = CX0 + (CW - QS) / 2, 13.2
rect(qx, qy, QS, QS, WHITE, name='QR backing')
pic(f'{A}/qr_results.png', qx + 0.15, qy + 0.15, QS - 0.3, QS - 0.3, name='QR: full results')
text(MX, qy + QS + 0.2, MW, 1.0, [[('Scan for the full results: ', True),
                                   ('every well, every photo, and the code', False)]],
     size=22, color=WHITE, align=PP_ALIGN.CENTER, name='QR caption')

# ---------------------------------------------------------------- right column (white): the evidence
RX, RW = 19.75, 6.45
def label(y, t, name):
    text(RX, y, RW, 0.42, [[(t, True)]], size=21, color=NAVY, name=name)

label(0.5, 'WHY IT MATTERS', 'Why heading')
pic(f'{A}/pipe_scale_public_domain.jpg', RX, 1.0, w=3.0, name='Scaled pipe photo')
text(RX, 3.65, 3.0, 0.5, ['Scale in a pipe. Photo: A. Yu. Lebedev, public domain, Wikimedia Commons'],
     size=10.5, color=GREY, name='Pipe credit')
text(RX + 3.2, 1.0, RW - 3.2, 1.05, [[('$1.4B', True)]], size=60, color=NAVY, name='Cost number')
text(RX + 3.2, 2.1, RW - 3.2, 1.6, ['a year: estimated cost of mineral scale to the oil and gas industry¹'],
     size=17, color=INK, line=1.0, name='Cost text')

label(4.3, 'THE PLATE AFTER 72 HOURS', 'Plate heading')
pp = pic(f'{A}/plate_after_72h.jpg', RX, 4.8, h=4.55, name='Plate photo')
cx = RX + pp.width / 914400 + 0.25
text(cx, 4.85, RX + RW - cx, 4.5, [
    '96-well plate, 84 wells filled',
    'Barium and sulfate at 0.02, 0.2, 2 and 4 mM each',
    'Each mix 3× in 1 M NaCl, 1× without',
    'Bright white wells: the 20\u00a0mM controls',
    'Rings: the close-ups'],
    size=16, after=6, bullet=0.22, name='Plate notes')

label(9.65, 'THE AMOUNT DECIDED WHAT WAS SEEN', 'Chart heading')
pic(f'{A}/chart_amount_vs_si.png', RX, 10.1, w=RW, name='Chart')
text(RX, 14.7, RW, 0.75, ['One dot per well. A line of amount separates seen from unseen; no line of SI does. '
                           'D8 (bottom) is the one unexplained exception.'],
     size=13.5, color=GREY, name='Chart caption')

label(15.5, 'MORE ONLINE', 'More heading')
qrs = [('qr_sop3d', '3-D animated procedure'), ('qr_photos', 'Plate photo record'), ('qr_repo', 'Code and data')]
QW = 1.5
for i, (k, t) in enumerate(qrs):
    x = RX + i * ((RW - QW) / 2)
    pic(f'{A}/{k}.png', x, 16.0, QW, QW, name=f'QR: {t}')
    text(x - 0.3, 17.55, QW + 0.6, 0.35, [t], size=13.5, color=INK, align=PP_ALIGN.CENTER, name=f'{t} label')

text(RX, 18.15, RW, 1.6, [
    '¹ A. Hamza et al., Energy & Fuels 35, 14401–14421 (2021), doi:10.1021/acs.energyfuels.1c02177',
    'SI and mass: PHREEQC, pitzer.dat, 25 °C. Whiteness: CIE L* of each well minus clear wells at the same spot.',
    'This work was done in the High Impact BYU Experiential Research (HIYER) program, BYU Mechanical Engineering.'],
    size=11, color=GREY, after=3, name='References and acknowledgements')

prs.save(OUT)
print('saved', OUT)
