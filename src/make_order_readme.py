"""START HERE guide at the root of each style folder (which option to pick, then what to print/send)."""
import os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import ParagraphStyle
W, H = A4

def make(style, sizes, path):
    S = style.title(); c = canvas.Canvas(path, pagesize=A4); c.setTitle(f'{S} - start here')
    M = 18*mm; y = H - 22*mm
    def t(x, y, s, size=10, bold=False, col=colors.black):
        c.setFillColor(col); c.setFont('Helvetica-Bold' if bold else 'Helvetica', size); c.drawString(x, y, s)
    t(M, y, f'START HERE - MemoMind One {S} files', 18, True); y -= 8*mm
    t(M, y, 'Each lens type has its own folder with everything for it: the part to print and the order sheet to send.', 10.5, col=colors.HexColor('#444444')); y -= 11*mm
    body = ParagraphStyle('b', fontName='Helvetica', fontSize=9.5, leading=12)
    hdr = ParagraphStyle('h', fontName='Helvetica-Bold', fontSize=9.5, leading=12, textColor=colors.white)
    P = lambda s, st=body: Paragraph(s, st)
    t(M, y, '1.  Which option is right for you?', 13, True); y -= 4*mm
    choose = [
        ('#2e7d32', 'clipin_flat/  -  RECOMMENDED for most people',
         'A drop-in frame that sits on the inside of your glasses frame. It pops in and out by hand - no glue, nothing '
         'permanent. Your lenses (prescription, photochromic or both) simply pop into the clip-in. Easy to remove and '
         'put back, and because the glasses stay untouched, they are <b>easy to resell</b> later.'),
        ('#2b4c7e', 'outer/  -  no prescription, or transition (photochromic) lenses',
         'Best for people who can see the screen fine without a prescription, or only need a weak one. Also the best '
         'choice if you just want <b>transition lenses</b>: they can be added with no prescription at all, which turns '
         'the glasses into the ultimate sunglasses. The lens sits in front of the factory glued lens.'),
        ('#b26a00', 'inner/  -  prescription, ADVANCED',
         'Best for people who need a prescription. The catch: the inner ledge behind the factory lens is very small, '
         'so a normal lens has very little to hold on to. You either need special lenses that are very flat, or you '
         'have to remove one of the factory lenses glued on the inside - <b>advanced difficulty</b>. This has not been '
         'tried or tested yet, so there is no guidance on how to do it.'),
    ]
    rows = []; ts = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                     ('LEFTPADDING', (0, 0), (-1, -1), 7), ('BOX', (0, 0), (-1, -1), 0.4, colors.HexColor('#999999'))]
    for i, (col, head, txt) in enumerate(choose):
        rows.append([P(f'<font color="{col}"><b>{head}</b></font><br/>{txt}')])
        ts += [('LINEBEFORE', (0, i), (0, i), 4, colors.HexColor(col)), ('LINEBELOW', (0, i), (0, i), 0.4, colors.HexColor('#cccccc'))]
    tb = Table(rows, colWidths=[W - 2*M]); tb.setStyle(TableStyle(ts))
    w, h = tb.wrap(W - 2*M, H); tb.drawOn(c, M, y - h); y -= h + 9*mm
    t(M, y, '2.  Open that folder - what to print and send', 13, True); y -= 4*mm
    rows = [[P('Folder', hdr), P('Where it goes / edge', hdr), P('Print / send these files', hdr), P('Size per lens', hdr)]]
    info = [('CLIPIN_SLIM', 'clipin_flat', '<b>Removable clip-in</b> insert - print it flat, heat-bend the bridge ~2.5 deg per side. Bevelled lens, flat front, thin high-index.', 'CLIPIN_SLIM_FLAT_inner_frame'),
            ('OUTER', 'outer', 'In <b>front</b> of the glued lens. Flat edge, no bevel.', 'OUTER_trace_frame'),
            ('INNER', 'inner', 'Pressed into the lip <b>behind</b> the glued lens, glued at the edge. Flat edge.', 'INNER_trace_frame')]
    for k, folder, desc, part in info:
        a = sizes[k.lower()]
        rows.append([P(f'<b>{folder}/</b>'), P(desc), P(f'<font size=8>print: {part}_{S}.3mf<br/>send: {k}_lens_order_{S}.pdf<br/>+ {k}_lens_shape_mm_{S}.dxf</font>'),
                     P(f"{a['A']:.2f} x {a['B']:.2f} mm<br/>bridge {a['DBL']:.2f} mm")])
    tb = Table(rows, colWidths=[25*mm, 50*mm, 66*mm, 33*mm])
    tb.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2b4c7e')), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#eef2f8')]),
                            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#999999')), ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]))
    w, h = tb.wrap(W - 2*M, H); tb.drawOn(c, M, y - h); y -= h + 10*mm
    t(M, 14*mm, 'Continued on page 2.', 8, col=colors.HexColor('#777777'))
    c.showPage(); y = H - 22*mm
    t(M, y, '3.  Branded or GENERIC?', 13, True); y -= 7*mm
    for s in ['Every order PDF comes in two versions. They are identical except for one line at the top of page 1:',
              f'   - ...lens_order.pdf  names the frame ("MemoMind One smart glasses, style {S}").',
              '      Use it for the Taobao seller who makes MemoMind lenses.',
              '   - ...lens_order_GENERIC_...pdf  says "custom frame" instead.',
              '      Use it for a general lens lab that might refuse smart-glasses jobs.',
              'Send only ONE of the two - same sizes, same drawing, same instructions.']:
        t(M, y, s, 9.5); y -= 5.2*mm
    y -= 5*mm
    t(M, y, '4.  What each file is', 13, True); y -= 7*mm
    for s in ['.pdf  =  the order sheet (English + Chinese).  Page 1: sizes, edging rules, prescription table to fill in.',
              '              Page 2: the lens shape at true 1:1 size, with a 50 mm scale-check line.',
              '.dxf  =  the exact lens outline in millimetres, for the shop\'s cutting software. Always attach it.']:
        t(M, y, s, 9.5); y -= 5.2*mm
    y -= 5*mm
    t(M, y, '5.  Before you send', 13, True); y -= 7*mm
    for s in ['[ ]  Fill in your prescription and PD on page 1 (type into the PDF, or print, write and scan).',
              '[ ]  Tick the options you want: index, photochromic, blue-light, coating.',
              '[ ]  Attach the PDF + the matching DXF, and paste the short Chinese intro message.',
              '[ ]  Confirmed in real glasses: Gotham OUTER (+0.2), Gotham + Nomad slim flat clip-in. For anything else,',
              '       print the fit-test coupons / the insert first and check the fit.',
              '[ ]  Clip-in lenses: offer to mail the printed insert frame so the shop can trace it - most reliable.']:
        t(M, y, s, 9.5); y -= 5.6*mm
    t(M, 14*mm, 'Generated by memomind-lens-inserts.  All sizes per lens, in millimetres.', 8, col=colors.HexColor('#777777'))
    c.showPage(); c.save()

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(__file__))
    from mm_geometry import load_style
    import build_trace, make_order_sheet
    root = os.path.join(os.path.dirname(__file__), '..', 'frames')
    for st in ('gotham', 'archive', 'nomad'):
        S = load_style(st, None)
        sizes = {'outer': build_trace.shapes(S, 'outer')[2], 'inner': build_trace.shapes(S, 'inner')[2],
                 'clipin_slim': make_order_sheet.clipin_shape(S, 'slim')[2]}
        make(st, sizes, os.path.join(root, st, f'00_START_HERE_{st.title()}.pdf'))
        print(st, 'ok')
