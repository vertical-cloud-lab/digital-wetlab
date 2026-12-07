# Preview renderer: rebuilds each shape of the .pptx (rectangles, pictures, text boxes with runs and bullets)
# as absolutely positioned HTML, for a headless-Chrome screenshot. Arial and Liberation Sans share metrics.
import sys, os, html
from pptx import Presentation
from pptx.oxml.ns import qn

src, outdir = sys.argv[1:3]
os.makedirs(f'{outdir}/img', exist_ok=True)
prs = Presentation(src); s = prs.slides[0]
E = 914400
W, H = prs.slide_width / E, prs.slide_height / E
out = [f'<html><head><meta charset="utf-8"><style>body{{margin:0}} #slide{{position:relative;width:{W}in;height:{H}in;'
       'background:#fff;overflow:hidden;font-family:"Liberation Sans",Arial,sans-serif} .a{position:absolute} '
       'p{margin:0}</style></head><body><div id="slide">']
for n, sh in enumerate(s.shapes):
    x, y, w, h = sh.left / E, sh.top / E, sh.width / E, sh.height / E
    box = f'left:{x}in;top:{y}in;width:{w}in;height:{h}in;'
    if sh.shape_type == 13:
        fn = f'img/{n}.{sh.image.ext}'; open(f'{outdir}/{fn}', 'wb').write(sh.image.blob)
        out.append(f'<img class="a" src="{fn}" style="{box}">')
    elif sh.shape_type == 1:
        out.append(f'<div class="a" style="{box}background:#{sh.fill.fore_color.rgb};"></div>')
    elif sh.has_text_frame:
        ps = []
        for p in sh.text_frame.paragraphs:
            pPr = p._p.find(qn('a:pPr'))
            marL = int(pPr.get('marL', 0)) / E if pPr is not None else 0
            ind = int(pPr.get('indent', 0)) / E if pPr is not None else 0
            bu = pPr is not None and pPr.find(qn('a:buChar')) is not None
            al = {None: 'left', 1: 'left', 2: 'center', 3: 'right'}.get(p.alignment if p.alignment is None else int(p.alignment), 'left')
            ls = (p.line_spacing or 1.0) * 1.17
            sa = p.space_after.pt if p.space_after is not None else 0
            sz = max((r.font.size.pt for r in p.runs if r.font.size), default=18)
            from pptx.text.text import _Run
            parts = []
            for ch in p._p:
                if ch.tag == qn('a:br'):
                    parts.append('<br>')
                elif ch.tag == qn('a:r'):
                    r = _Run(ch, p)
                    parts.append(f'<span style="font-size:{r.font.size.pt}pt;font-weight:{"bold" if r.font.bold else "normal"};'
                                 f'color:#{r.font.color.rgb}">{html.escape(r.text)}</span>')
            runs = ''.join(parts)
            bul = f'<span style="display:inline-block;width:{-ind}in;margin-left:{ind}in;color:#0062B8;font-size:{sz}pt">•</span>' if bu else ''
            ps.append(f'<p style="text-align:{al};line-height:{ls};margin-bottom:{sa}pt;padding-left:{marL}in;font-size:{sz}pt">{bul}{runs}</p>')
        out.append(f'<div class="a" style="{box}outline:0px solid red">{"".join(ps)}</div>')
out.append('</div></body></html>')
open(f'{outdir}/preview.html', 'w').write('\n'.join(out))
print('shapes', len(s.shapes), 'size', W, H)
