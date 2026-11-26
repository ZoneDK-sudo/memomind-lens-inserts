"""Bilingual (English / Chinese) lens-cutting order sheets + DXF for every style and lens type.

Each sheet: page 1 = order (size, edging rules, prescription table, options), page 2 = true 1:1 drawing.
'branded' names the MemoMind One frame; 'generic' just says custom frame (for general labs).
"""
import os, sys, numpy as np
from shapely.geometry import LinearRing
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
sys.path.insert(0, os.path.dirname(__file__))
from mm_common import resample
import build_trace, build_clipin

FONT = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
pdfmetrics.registerFont(TTFont('WQY', FONT, subfontIndex=0)); CJK = 'WQY'
W, H = A4

FLAT = [('FLAT edge (rimless). NO bevel, NO safety bevel, NO groove.', '平边（无框磨边）。不要磨尖边，不要倒安全角，不要开槽。'),
        ('Cut to the EXACT size in the drawing. Size adjustment 0 - do not enlarge or shrink.', '严格按图纸尺寸加工，尺寸补偿为0，不要放大或缩小。')]
KINDS = {
  'outer': dict(title=('Outer lens', '外层镜片'), edge=FLAT + [
        ('Front surface as flat as possible (lowest base curve available).', '镜片前表面尽量平（尽量低的基弯）。')],
        note=('The lens sits in a recess in front of the existing lens, so the shape and size must be exact.',
              '镜片装入原装镜片前面的凹槽内，形状和尺寸必须准确。')),
  'inner': dict(title=('Inner lens', '内层镜片'), edge=FLAT + [
        ('Edge thickness about 1.5-2.5 mm. Back surface may be curved as normal.', '边厚约1.5-2.5毫米，后表面正常弧度即可。')],
        note=('The lens is pressed into a shallow recess behind the existing lens and glued around the edge; the size must be exact.',
              '镜片压入原装镜片后面的浅槽内并在边缘点胶固定，尺寸必须准确。')),
  'clipin': dict(title=('Clip-in insert lens (standard)', '插片式镜框镜片（标准款）'), edge=[
        ('Normal V-BEVEL edge (standard full-rim bevel). The drawing = bevel apex (groove bottom of the frame).', '普通尖边（全框标准尖边）。图纸轮廓 = 尖边顶点（镜框槽底）。'),
        ('Cut to the EXACT size in the drawing. Size adjustment 0 - do not enlarge or shrink.', '严格按图纸尺寸加工，尺寸补偿为0，不要放大或缩小。'),
        ('Front surface as flat as possible (base curve 2 or lower).', '镜片前表面尽量平（基弯2或更低）。')],
        note=('The lenses snap into a separate 3D-printed insert frame (110-degree V groove). I can mail the frame if you prefer to trace it.',
              '镜片装入单独的3D打印插片镜框（110度V形槽）。如需扫描镜框，我可以把镜框寄给您。')),
  'clipin_slim': dict(title=('Clip-in insert lens (slim)', '插片式镜框镜片（超薄款）'), edge=[
        ('Normal V-BEVEL edge. The drawing = bevel apex (groove bottom of the frame, 0.65 mm deep groove).', '普通尖边。图纸轮廓 = 尖边顶点（镜框槽底，槽深0.65毫米）。'),
        ('Cut to the EXACT size in the drawing. Size adjustment 0 - do not enlarge or shrink.', '严格按图纸尺寸加工，尺寸补偿为0，不要放大或缩小。'),
        ('FLAT front: plano / 0.5 base (max 1.0). High index 1.67 or 1.74, edge about 1.5-2.5 mm.', '前表面平：平光或0.5基弯（最多1.0）。高折射率1.67或1.74，边厚约1.5-2.5毫米。')],
        note=('The lenses snap into a thin 3D-printed insert frame that sits very close to an existing lens; a flat front is required.',
              '镜片装入很薄的3D打印插片镜框，紧贴原有镜片，前表面必须平。')),
}
COMMON_EDGE = [('The drawing is viewed from the FRONT: right eye (R) is on the LEFT of the page.', '图纸为正面视图：右眼（R）在图纸左边。'),
               ('Please check the first lens against the drawing before cutting the second.', '请先加工一片并与图纸核对，再加工第二片。')]

def clipin_shape(S, preset):
    AP, UC = build_clipin.build(S, preset, outline_only=True)
    od = resample(AP, 0.25)
    os_ = np.c_[2*UC - od[:, 0], od[:, 1]][::-1]
    cy = od[:, 1].min()
    od = od - [UC, cy]; os_ = os_ - [UC, cy]
    info = dict(A=round(float(np.ptp(od[:, 0])), 2), B=round(float(np.ptp(od[:, 1])), 2),
                circumference=round(LinearRing(od).length, 2), DBL=round(float(os_[:, 0].min() - od[:, 0].max()), 2))
    return od, os_, info

def write_dxf(path, od, os_):
    L = ["0", "SECTION", "2", "ENTITIES"]
    for p in (od, os_):
        L += ["0", "LWPOLYLINE", "8", "0", "90", str(len(p)), "70", "1"]
        for x, y in p: L += ["10", f"{x:.4f}", "20", f"{y:.4f}"]
    open(path, 'w').write("\n".join(L + ["0", "ENDSEC", "0", "EOF"]))

def sheet(path, style, kind, od, os_, info, branded):
    K = KINDS[kind]; M = 16*mm
    c = canvas.Canvas(path, pagesize=A4); c.setTitle(f'Lens cutting order - {style} {K["title"][0]}')
    def txt(x, y, s, size=10, font='Helvetica', col=(0, 0, 0)):
        c.setFillColorRGB(*col); c.setFont(font, size); c.drawString(x, y, s)
    y = H - 20*mm
    txt(M, y, f'Custom lens order - cut to shape before shipping', 16, 'Helvetica-Bold'); y -= 7*mm
    txt(M, y, '定制镜片订单 - 发货前请按图纸形状加工', 14, CJK); y -= 6*mm
    if branded:
        fr = f'Frame: MemoMind One smart glasses, style {style.title()} - {K["title"][0]}   /   镜架：MemoMind One 智能眼镜（{style.title()} 款）- {K["title"][1]}'
    else:
        fr = f'Frame: custom frame - {K["title"][0]}   /   镜架：定制镜框 - {K["title"][1]}'
    txt(M, y, fr, 8.5, CJK, (0.3, 0.3, 0.3)); y -= 9*mm
    c.setStrokeColorRGB(0.8, 0.8, 0.8); c.line(M, y+3*mm, W-M, y+3*mm)
    txt(M, y-2*mm, '1. Lens shape and size (per lens)  /  镜片形状与尺寸（每片）', 11.5, CJK); y -= 9*mm
    rows = [('Width (A) / 宽度', f"{info['A']:.2f} mm"), ('Height (B) / 高度', f"{info['B']:.2f} mm"),
            ('Circumference / 周长', f"{info['circumference']:.2f} mm"), ('Bridge, DBL / 鼻梁距', f"{info['DBL']:.2f} mm"),
            ('Shape file / 形状文件', '1:1 drawing on page 2 + DXF file (mm)  /  第2页1:1图纸 + DXF文件（毫米）')]
    for k, v in rows: txt(M+4*mm, y, k, 10, CJK); txt(M+62*mm, y, v, 10, CJK); y -= 6.2*mm
    y -= 3*mm
    txt(M, y, '2. Edging - very important  /  磨边要求（非常重要）', 11.5, CJK); y -= 8*mm
    for en, zh in K['edge'] + COMMON_EDGE:
        c.setFillColorRGB(0.85, 0.1, 0.1); c.circle(M+5*mm, y+1.2*mm, 1.1*mm, fill=1, stroke=0)
        txt(M+9*mm, y, en, 9, 'Helvetica'); txt(M+9*mm, y-4.4*mm, zh, 9, CJK, (0.25, 0.25, 0.25)); y -= 10.2*mm
    y -= 1*mm
    txt(M, y, '3. Prescription and lens options  /  处方与镜片选项', 11.5, CJK); y -= 7*mm
    cols = ['', 'SPH 球镜', 'CYL 柱镜', 'AXIS 轴位', 'ADD 下加光', 'PD 单眼瞳距', 'Height 瞳高']
    cw = [22*mm, 24*mm, 24*mm, 24*mm, 24*mm, 26*mm, 24*mm]; x0 = M+2*mm; rh = 8*mm
    c.setStrokeColorRGB(0.5, 0.5, 0.5); c.setLineWidth(0.6)
    for r, lab in enumerate(['', 'R (OD) 右眼', 'L (OS) 左眼']):
        x = x0
        for j, w in enumerate(cw):
            c.rect(x, y-rh*r, w, -rh, stroke=1, fill=0)
            txt(x+1.5*mm, y-rh*r-5.3*mm, cols[j] if r == 0 else (lab if j == 0 else ''), 8.5, CJK); x += w
    y -= 3*rh + 5*mm
    for s in ['Index / 折射率:  [ ] 1.56   [ ] 1.60   [ ] 1.67   [ ] 1.74',
              'Photochromic / 变色:  [ ] yes 是   colour 颜色: ________',
              'Blue-light filter / 防蓝光:  [ ] yes 是        Coating / 膜层: ____________',
              'Quantity / 数量:  1 pair (R + L) / 1副（左右各一片）']:
        txt(M+4*mm, y, s, 9.5, CJK); y -= 6*mm
    y -= 2*mm
    txt(M, y, '4. Notes  /  备注', 11.5, CJK); y -= 7*mm
    for en, zh in [K['note'], ('I can mail printed sample lenses of the exact shape if you prefer to trace a sample.', '如需按样片加工，我可以把1:1打印的样片寄给您。')]:
        txt(M+4*mm, y, en, 8.5, 'Helvetica'); txt(M+4*mm, y-4.3*mm, zh, 8.5, CJK, (0.25, 0.25, 0.25)); y -= 10.2*mm
    txt(M, 12*mm, 'Page 1 of 2  /  第1页，共2页', 8, CJK, (0.5, 0.5, 0.5)); c.showPage()
    # ---- page 2: 1:1 drawing
    txt(M, H-18*mm, '1:1 lens shape - PRINT AT 100% (actual size, no scaling)', 14, 'Helvetica-Bold')
    txt(M, H-25*mm, '1:1 镜片形状图 - 请按100%实际尺寸打印（不要缩放）', 12, CJK)
    edge_en = 'Flat edge, no bevel, no groove' if kind in ('outer', 'inner') else 'V-bevel edge - outline = bevel apex'
    edge_zh = '平边，不要磨尖边，不要开槽' if kind in ('outer', 'inner') else '尖边 - 轮廓为尖边顶点'
    txt(M, H-32*mm, f'Viewed from the FRONT  /  正面视图        {edge_en}  /  {edge_zh}', 9.5, CJK, (0.6, 0, 0))
    cx = W/2; my = (min(od[:, 1].min(), os_[:, 1].min()) + max(od[:, 1].max(), os_[:, 1].max()))/2; cy = H/2 + 5*mm
    P = lambda p: (cx + p[0]*mm, cy + (p[1]-my)*mm)
    blue = (0.1, 0.3, 0.8)
    for pts, lab, zh, left in [(od, 'R (OD) right eye', '右眼', True), (os_, 'L (OS) left eye', '左眼', False)]:
        c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(0.35)
        path = c.beginPath(); path.moveTo(*P(pts[0]))
        for q in pts[1:]: path.lineTo(*P(q))
        path.close(); c.drawPath(path, stroke=1, fill=0)
        bx = (pts[:, 0].min()+pts[:, 0].max())/2; by = (pts[:, 1].min()+pts[:, 1].max())/2; X, Y = P((bx, by))
        c.setLineWidth(0.25); c.line(X-3*mm, Y, X+3*mm, Y); c.line(X, Y-3*mm, X, Y+3*mm)
        txt(X-14*mm, Y-8*mm, lab, 8.5); txt(X-4*mm, Y-12*mm, zh, 8.5, CJK)
        x1, _ = P((pts[:, 0].min(), 0)); x2, _ = P((pts[:, 0].max(), 0)); _, ylo = P((0, pts[:, 1].min())); _, yhi = P((0, pts[:, 1].max()))
        c.setStrokeColorRGB(*blue); c.setLineWidth(0.3)
        yd = ylo-6*mm; c.line(x1, yd, x2, yd); c.line(x1, yd-1.5*mm, x1, yd+1.5*mm); c.line(x2, yd-1.5*mm, x2, yd+1.5*mm)
        txt((x1+x2)/2-14*mm, yd-4.5*mm, f"A = {info['A']:.2f} mm", 8, 'Helvetica', blue)
        xd = (x1-5*mm) if left else (x2+5*mm); c.line(xd, ylo, xd, yhi); c.line(xd-1.5*mm, ylo, xd+1.5*mm, ylo); c.line(xd-1.5*mm, yhi, xd+1.5*mm, yhi)
        c.saveState(); c.translate(xd-(2*mm if left else -4*mm), (ylo+yhi)/2-12*mm); c.rotate(90)
        txt(0, 0, f"B = {info['B']:.2f} mm", 8, 'Helvetica', blue); c.restoreState()
    xa, _ = P((od[:, 0].max(), 0)); xb, _ = P((os_[:, 0].min(), 0)); _, yt = P((0, max(od[:, 1].max(), os_[:, 1].max())))
    c.setStrokeColorRGB(*blue); yb = yt+5*mm; c.line(xa, yb, xb, yb); c.line(xa, yb-1.5*mm, xa, yb+1.5*mm); c.line(xb, yb-1.5*mm, xb, yb+1.5*mm)
    txt((xa+xb)/2-13*mm, yb+2.5*mm, f"DBL = {info['DBL']:.2f} mm", 8, 'Helvetica', blue)
    c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(0.8); sx, sy = M, 40*mm
    c.line(sx, sy, sx+50*mm, sy); c.line(sx, sy-2*mm, sx, sy+2*mm); c.line(sx+50*mm, sy-2*mm, sx+50*mm, sy+2*mm)
    txt(sx, sy+4*mm, 'Scale check: this line must measure exactly 50 mm  /  比例校验：此线必须为50毫米', 8.5, CJK)
    c.rect(W-M-30*mm, sy-2*mm, 30*mm, 30*mm, stroke=1, fill=0); txt(W-M-30*mm, sy+30*mm, '30 x 30 mm square / 方框', 8, CJK)
    txt(M, 26*mm, f"Per lens: A {info['A']:.2f}  B {info['B']:.2f}  circumference {info['circumference']:.2f}  DBL {info['DBL']:.2f} (mm). Exact shape also supplied as DXF.", 8.5)
    txt(M, 21*mm, f"每片：宽 {info['A']:.2f}  高 {info['B']:.2f}  周长 {info['circumference']:.2f}  鼻梁距 {info['DBL']:.2f}（毫米）。精确形状另附DXF文件。", 8.5, CJK)
    txt(M, 12*mm, 'Page 2 of 2  /  第2页，共2页', 8, CJK, (0.5, 0.5, 0.5))
    c.showPage(); c.save()

def make_all(S, outroot):
    style = S['name']; res = {}
    shapes = {'outer': build_trace.shapes(S, 'outer'), 'inner': build_trace.shapes(S, 'inner'),
              'clipin_slim': clipin_shape(S, 'slim')}
    for kind, (od, os_, info) in shapes.items():
        d = os.path.join(outroot, style, {'outer': 'outer', 'inner': 'inner', 'clipin_slim': 'clipin_flat'}[kind]); os.makedirs(d, exist_ok=True)
        base = f"{kind.upper()}_lens"; X = "_" + style.title()
        write_dxf(f'{d}/{base}_shape_mm{X}.dxf', od, os_)
        sheet(f'{d}/{base}_order{X}.pdf', style, kind, od, os_, info, True)
        sheet(f'{d}/{base}_order_GENERIC{X}.pdf', style, kind, od, os_, info, False)
        res[kind] = info
    return res
