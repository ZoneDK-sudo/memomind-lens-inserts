"""OUTER / INNER tracing frames, fit-test coupons, labelled mock lenses, 1:1 shape sheet.

kind='outer' : lens sits in front of the glued front lens (shape = frame opening in front of it)
kind='inner' : lens sits in the 0.8 mm lip behind the glued rear lens (shape = that pocket)
Lab instructions for both: trace as full-rim, cut FLAT edge (rimless), no bevel, size adjustment 0.
"""
import os, json, numpy as np
from shapely.geometry import Polygon, LinearRing, box
from shapely import affinity
from mm_common import *
from mm_geometry import smooth_outline

OFFSET = 0.20        # mm per side over the CAD outline (confirmed by fit test on Gotham outer)
GD, FB = 0.8, 1.0    # groove depth, half of the 2.0 mm flat groove bottom (lab-proven profile)
T, WOUT = 6.5, 5.5   # eyewire thickness, material outside the groove bottom

def shapes(S, kind, offset=OFFSET):
    key, fr = ('opening', 'front') if kind == 'outer' else ('pocket', 'rear')
    out = {}
    for s in ('OD', 'OS'):
        f = S[s][fr]; P = Polygon(resample(smooth_outline(f[key]).buffer(offset, join_style=1)))
        out[s] = (P, f)
    # place both true-shape outlines with the real boxed centres / DBL (wrap removed)
    n0 = S['OD'][fr]['n'] + S['OS'][fr]['n']; n0[0] = 0; n0 /= np.linalg.norm(n0)
    u0 = np.array([1., 0, 0]); v0 = np.cross(n0, u0)
    pl = {}
    for s, (P, f) in out.items():
        pts = np.array(P.exterior.coords)[:-1]
        W = f['c'] + pts[:, :1]*f['u'] + pts[:, 1:]*f['v']
        pr = np.stack([W @ u0, W @ v0], -1)
        pl[s] = (pts, pr)
    od, prd = pl['OD']; os_, prs = pl['OS']
    dbl = prs[:, 0].min() - prd[:, 0].max()
    od2 = od + [prd[:, 0].max() - od[:, 0].max(), prd[:, 1].mean() - od[:, 1].mean()]
    os2 = os_ + [prs[:, 0].min() - os_[:, 0].min(), prs[:, 1].mean() - os_[:, 1].mean()]
    cx = (od2[:, 0].max() + os2[:, 0].min()) / 2; cy = min(od2[:, 1].min(), os2[:, 1].min())
    od2 = od2 - [cx, cy]; os2 = os2 - [cx, cy]
    info = dict(A=round(float(np.ptp(od2[:, 0])), 2), B=round(float(np.ptp(od2[:, 1])), 2),
                circumference=round(LinearRing(od2).length, 2), DBL=round(float(dbl), 2), offset_per_side=offset)
    return od2, os2, info

def ring_solid(pts):
    P = Polygon(pts); apex = resample(P)
    prof = [(-2.6, -0.5), (-GD, -0.5), (-GD, T/2 - FB - GD), (0, T/2 - FB), (0, T/2 + FB),
            (-GD, T/2 + FB + GD), (-GD, T + 0.5), (-2.6, T + 0.5)]
    slab = extrude(P.buffer(WOUT, join_style=1).difference(P.buffer(-2.2, join_style=1)), 0, T)
    return slab - loft(apex, prof)

def trace_frame(od, os_, label):
    frame = ring_solid(od) + ring_solid(os_)
    top = max(od[:, 1].max(), os_[:, 1].max()); xl = od[:, 0].max(); xr = os_[:, 0].min()
    ODp, OSp = Polygon(od), Polygon(os_)
    br = box(xl - 2, top - 10.5, xr + 2, top + WOUT).difference(ODp.buffer(1.0)).difference(OSp.buffer(1.0))
    frame = frame + extrude(br, 0, T)
    for p, sgn, lab in [(od, -1, 'R'), (os_, 1, 'L')]:
        xt = p[:, 0].min() if sgn < 0 else p[:, 0].max(); yc = p[:, 1].max() - 9
        tab = box(min(xt, xt + sgn*(WOUT+7)), yc - 6, max(xt, xt + sgn*(WOUT+7)), yc + 6).difference(Polygon(p).buffer(1.0))
        frame = frame + extrude(tab, 0, T)
        frame = engrave(frame, lab, 6.0, xt + sgn*(WOUT+3.4), yc, T, 0.6)
    frame = engrave(frame, label, 3.0, 0, top - 3.0, T, 0.5)
    return from_m(frame)

def coupon(P, lines, thick=1.5):
    pl = extrude(P, 0, thick)
    for txt, size, dy in lines:
        pl = engrave(pl, txt, size, P.centroid.x, P.centroid.y + dy, thick, 0.4)
    return pl

def build(S, kind, outdir):
    os.makedirs(outdir, exist_ok=True); K = kind.upper(); res = {}; X = '_' + S['name'].title()
    od, os_, info = shapes(S, kind)
    res['trace_frame'] = finalize(trace_frame(od, os_, K), f'{outdir}/{K}_trace_frame{X}', 1)
    # labelled mock lenses (+0.2) - text reads from the front for OUTER, from the wearer side for INNER
    R, L = Polygon(od), Polygon(os_)
    if kind == 'inner': R, L = affinity.scale(R, -1, 1), affinity.scale(L, -1, 1)
    acc = None
    for P, lab in [(R, 'R'), (L, 'L')]:
        c = coupon(P, [(lab, 9, 5.5), (K, 3.6, -3.5), ('NO BEVEL', 3.6, -9)])
        finalize(from_m(c), f'{outdir}/{K}_mock_lens_{lab}{X}', 1)
        acc = c if acc is None else acc + c
    res['mock_lenses'] = finalize(from_m(acc), f'{outdir}/{K}_mock_lenses_R_and_L{X}', 2)
    # fit-test coupons: CAD outline +0.0 / +0.1 / +0.2 / +0.3
    base0, _, _ = shapes(S, kind, offset=0.0); B = Polygon(base0)
    B = affinity.translate(B, -B.centroid.x, -B.centroid.y)
    acc = None
    for i, off in enumerate([0.0, 0.1, 0.2, 0.3]):
        c = coupon(B.buffer(off, join_style=1), [(K, 4, 6), (f'+{off:.1f}' if off else '0.0', 7, -5)]).translate([0, -i*(B.bounds[3]-B.bounds[1]+5), 0])
        acc = c if acc is None else acc + c
    res['fit_test_coupons'] = finalize(from_m(acc), f'{outdir}/{K}_fit_test_coupons_0_to_+0.3{X}', 4)
    # 1:1 drawing + DXF come from make_order_sheet.py (order PDF in the same folder)
    info['files_ok'] = res
    json.dump(info, open(f'{outdir}/{K}_measurements{X}.json', 'w'), indent=1)
    return info

def shape_sheet(od, os_, info, K, pdf, dxf, style):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(297/25.4, 210/25.4)); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-148.5, 148.5); ax.set_ylim(-105, 105); ax.axis('off'); oy = -15
    for p, lab in [(od, 'R (OD) - right eye'), (os_, 'L (OS) - left eye')]:
        q = np.vstack([p, p[:1]]); ax.plot(q[:, 0], q[:, 1] + oy, 'k', lw=0.6); c = p.mean(0)
        ax.plot([c[0]-3, c[0]+3], [c[1]+oy]*2, 'k', lw=.3); ax.plot([c[0]]*2, [c[1]+oy-3, c[1]+oy+3], 'k', lw=.3)
        ax.text(c[0], c[1]+oy-6, lab, ha='center', fontsize=8)
    ax.text(0, oy + max(od[:, 1].max(), os_[:, 1].max()) + 4, 'VIEWED FROM FRONT', ha='center', fontsize=9, weight='bold')
    ax.text(-138, 92, f'MemoMind One {style.title()} - {K} lens shape (1:1, print at 100% / actual size)', fontsize=11, weight='bold')
    ax.text(-138, 80, f"Each eye: A = {info['A']} mm   B = {info['B']} mm   circumference = {info['circumference']} mm   DBL = {info['DBL']} mm\n"
            f"Shape = CAD outline +{info['offset_per_side']:.2f} mm per side. Edge: FLAT (rimless), NO bevel / NO groove, size adjustment 0.",
            fontsize=8, va='top')
    ax.plot([-138, -88], [-95, -95], 'k', lw=1); [ax.plot([x, x], [-97, -93], 'k', lw=1) for x in (-138, -88)]
    ax.text(-113, -91, '50 mm scale check', ha='center', fontsize=7)
    fig.savefig(pdf); plt.close(fig)
    L = ["0", "SECTION", "2", "ENTITIES"]
    for p in (od, os_):
        L += ["0", "LWPOLYLINE", "8", "0", "90", str(len(p)), "70", "1"]
        for x, y in p: L += ["10", f"{x:.4f}", "20", f"{y:.4f}"]
    open(dxf, 'w').write("\n".join(L + ["0", "ENDSEC", "0", "EOF"]))
