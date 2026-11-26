"""Removable ONAI-style clip-in prescription frame that friction-fits the 0.8 mm lip behind the glued lens.

* complete rim per eye with a 110deg V groove - the lab traces THIS frame and cuts normal BEVELED lenses
* open-top slits beside a centre bridge block so the nose-pad arms pass through (pads end up on the wearer side)
* bridge follows the glasses' own nose arch; top temple corners fill the pocket in front of the hinge housing
* real wrap / pantoscopic tilt baked in (printed eye-side down with supports)
"""
import os, json, numpy as np, trimesh, manifold3d as m3d
from shapely.geometry import Polygon, LinearRing, box, MultiPoint
from shapely.ops import unary_union
from shapely import affinity
from mm_common import *
from mm_geometry import smooth_outline, heightmap, rear_face

PRESETS = {
    'standard': dict(T=5.3, W=2.7, GD=0.9, GZ=3.0, BD=4.3, E=0.8),
    'slim':     dict(T=3.6, W=2.1, GD=0.65, GZ=2.0, BD=3.6, E=0.6),
}
# which face of the flat clip-in gets the nose-pad wire grooves (user feedback 2026-11-21: Archive needs them on the eye side)
WIRE_SIDE = {'archive': 'eye'}
FIT = 0.10   # mm per side over the lip pocket (friction)
HF = 0.05
FLAT_DIL = False

def footprint(pts, buf):
    hs = []
    for v0 in np.arange(pts[:, 1].min(), pts[:, 1].max(), 0.3):
        q = pts[(pts[:, 1] >= v0 - 0.05) & (pts[:, 1] <= v0 + 0.35)][:, :2]
        if len(q) >= 3: hs.append(MultiPoint([tuple(x) for x in q]).convex_hull)
    return unary_union(hs).buffer(buf, join_style=1)

def build(S, preset, outdir=None, fit=FIT, outline_only=False, flat=False, bridge_mode=None, wire_side='lens'):
    p_ = PRESETS[preset]; T, W, GD, GZ, BD, E = p_['T'], p_['W'], p_['GD'], p_['GZ'], p_['BD'], p_['E']
    GH = GD*np.tan(np.radians(55))
    V, G, ids, X0 = S['V'], S['G'], S['ids'], S['X0']
    fr = S['OD']['rear']; c, n, u, v, back = fr['c'], fr['n'], fr['u'], fr['v'], fr['back']
    loc = lambda P: np.stack([(P-c)@u, (P-c)@v, back-(P-c)@n], -1)
    FACE = rear_face(S); F1 = FACE + 0.1          # lip depth / where parts may sit on the rear face
    ODp = Polygon(resample(smooth_outline(fr['pocket']).buffer(fit, join_style=1)))
    umin, vmin, umax, vmax = ODp.bounds
    vref = vmax - 4
    UC = float((X0 - c[0] - vref*v[0] - (back-2.0)*n[0]) / u[0])          # mirror plane in local u
    A = loc(V[np.unique(G[ids['arm']]['f'])]); A = A[loc(V[np.unique(G[ids['arm']]['f'])])[:, 0] > -1e9]
    aw = V[np.unique(G[ids['arm']]['f'])]; A = loc(aw[aw[:, 0] < X0 + 1.5])
    # ---- where the nose-pad wire crosses the insert's depth -> slits (open to the top)
    leg = A[(A[:, 0] > 0) & (A[:, 2] > FACE + 0.15) & (A[:, 2] < T + 0.4)]
    K = footprint(leg, 0.45); Kv = K.bounds[1]
    SL = unary_union([affinity.translate(K, 0, dv) for dv in np.arange(0, 16, 0.25)]).buffer(0.05)
    SL = SL.buffer(0.3, join_style=1).buffer(-0.3, join_style=1)
    # ---- rim: keep the lens shape; relieve only the rim's outer edge where the wire is in front of the groove
    leg2 = A[(A[:, 0] > 0) & (A[:, 2] > FACE + 0.15) & (A[:, 2] < GZ + GH + 0.1)]
    K2 = footprint(leg2, 0.3) if len(leg2) > 3 else Polygon()
    Rm = biggest(ODp.difference(K2))
    Rm = biggest(Rm.buffer(1.5, join_style=1).buffer(-1.5, join_style=1).difference(K2.buffer(0.02)))
    Rm = Polygon(resample(Rm.buffer(-1.0, join_style=1).buffer(1.0, join_style=1)))
    AP = ODp.buffer(-(W-GD), join_style=1).intersection(Rm.buffer(-1.2, join_style=1))
    AP = biggest(AP).buffer(-2.0, join_style=1).buffer(2.0, join_style=1)
    AP = Polygon(resample(biggest(AP.intersection(Rm.buffer(-1.2, join_style=1)))))
    LIP = AP.buffer(-GD, join_style=1)
    if outline_only:
        return AP, UC
    # ---- free flat rear face (for the temple flare and the corner fill)
    HM = heightmap(S, umin-12, umin+16, vmin-3, vmax+5, 0.25); Z = HM['Z']; r = HM['r']
    cells = [box(HM['u0']+j*r, HM['v0']+i*r, HM['u0']+(j+1)*r, HM['v0']+(i+1)*r)
             for i in range(Z.shape[0]) for j in range(Z.shape[1]) if (not np.isnan(Z[i, j])) and Z[i, j] <= FACE + 0.05]
    free = unary_union(cells).buffer(0.35, join_style=1).buffer(-0.35, join_style=1)
    free = unary_union([Polygon(g.exterior) for g in (free.geoms if hasattr(free, 'geoms') else [free])]) if False else free
    free = unary_union([Polygon(g.exterior, [h for h in g.interiors if Polygon(h).area > 2.0]) for g in (free.geoms if hasattr(free, 'geoms') else [free])])
    freeS = free.buffer(-0.15, join_style=1).buffer(-0.5, join_style=1).buffer(0.5, join_style=1)
    Hgt = vmax - vmin
    fl = unary_union([ODp.buffer(0.9, join_style=1).intersection(box(umin-13, vmin+0.4*Hgt, umin+12.3, vmin+0.67*Hgt)), Rm])
    fl = fl.buffer(5.0, join_style=1).buffer(-5.0, join_style=1).intersection(ODp.buffer(0.9, join_style=1))
    fl = fl.intersection(freeS.union(Rm)).buffer(-0.2, join_style=1).buffer(0.2, join_style=1).union(Rm)
    ring2d = Rm.difference(LIP)
    eye = (extrude(ring2d, HF, F1 + 0.01) + extrude(fl.difference(LIP), F1, T))
    e = E; k = GH/GD
    eye = eye - loft(resample(AP), [(-(GD+e), GZ-GH-e*k), (0, GZ), (-(GD+e), GZ+GH+e*k)])
    SL = SL.difference(Rm.buffer(0.05, join_style=1))
    # ---- frame silhouette curves (top edge, nose arch)
    FP = np.vstack([V[np.unique(G[g]['f'])] for g in ids['frame']]); FP = loc(FP[FP[:, 0] < X0 + 2])
    FU, FV, FH = FP[:, 0], FP[:, 1], FP[:, 2]
    def curve(us, fn, win, sm):
        vals = np.array([fn(FV[(np.abs(FU-x) < win) & (FH > -3.0) & (FH < 3.8)]) if ((np.abs(FU-x) < win) & (FH > -3.0) & (FH < 3.8)).any() else np.nan for x in us])
        ok = ~np.isnan(vals); vals = np.interp(us, us[ok], vals[ok])
        return np.convolve(np.pad(vals, sm, mode='edge'), np.ones(2*sm+1)/(2*sm+1), mode='valid')
    us = np.arange(Rm.bounds[2]-8, UC+1.01, 0.5); tv = curve(us, np.max, 0.6, 2)
    under_top = Polygon([(us[0], -40)] + [(x, y-0.3) for x, y in zip(us, tv)] + [(us[-1], -40)])
    ua = np.arange(Rm.bounds[2]-5, UC+1.01, 0.25)
    va = np.array([FV[np.abs(FU-x) < 0.3].min() for x in ua])
    va = np.convolve(np.pad(va, 4, mode='edge'), np.ones(9)/9, mode='valid')
    above = Polygon([(ua[0], 60)] + [(x, y-0.2) for x, y in zip(ua, va)] + [(ua[-1], 60)])
    # ---- bridge. 'bottom' mode (Gotham/Nomad): block + saddle below where the wires cross, slits open at the TOP.
    #      'top' mode (no room above the nose arch): bar over the crossbar, slits open at the BOTTOM.
    sr = SL.bounds[2]; RX = Rm.bounds[2]
    kx = K.centroid.x; arch_at_k = float(np.interp(kx, ua, va))
    mode = 'bottom' if Kv - arch_at_k >= 2.5 else 'top'
    if bridge_mode: mode = bridge_mode
    if mode == 'bottom':
        block = box(sr, Kv-5.4, UC+0.6, vmax+12)
        saddle = box(RX-3.0, Kv-8.4, UC+0.6, Kv-0.4)
        br = unary_union([block, saddle, ring2d.intersection(box(RX-12, Kv-12.4, UC+0.6, vmax+12))])
        br = br.buffer(2.0, join_style=1).buffer(-2.0, join_style=1)
        br = br.difference(SL).intersection(under_top).difference(LIP.buffer(1.5, join_style=1)).intersection(box(RX-12, Kv-9.4, UC+0.6, vmax+12))
    else:
        cb = A[(A[:, 0] > K.bounds[0]) & (A[:, 0] < UC + 1) & (A[:, 2] < BD + 0.5)]
        cb_top = float(cb[:, 1].max()) + 0.45
        SL = unary_union([K] + [affinity.translate(K, 0, -dv) for dv in np.arange(0, 25, 0.25)]).buffer(0.05)
        SL = SL.buffer(0.3, join_style=1).buffer(-0.3, join_style=1).difference(Rm.buffer(0.05, join_style=1))
        sr = SL.bounds[2]
        xl0 = K.bounds[0] - 9.0
        topbar = Polygon([(xl0, cb_top-6), (UC+0.6, cb_top), (UC+0.6, vmax+12), (xl0+4, vmax+12)])
        topbar = topbar.intersection(box(xl0-5, cb_top-6, UC+0.6, vmax+12)).difference(box(xl0+8.5, -99, UC+1, cb_top))
        topbar = topbar.intersection(under_top).difference(Rm.buffer(-0.6, join_style=1))
        block = box(sr, arch_at_k - 2, UC+0.6, vmax+12)
        band = Rm.difference(Rm.buffer(-1.0, join_style=1)).intersection(box(K.bounds[0]-8, cb_top-6, UC+0.6, vmax+12))
        br = unary_union([topbar, block, band]).buffer(1.5, join_style=1).buffer(-1.5, join_style=1)
        br = br.intersection(under_top).buffer(-0.45, join_style=1).buffer(0.45, join_style=1)
        br = br.difference(SL).difference(LIP.buffer(1.5, join_style=1))
    rnd = 0.5 if mode == 'bottom' else 0.3
    br = br.buffer(-rnd, join_style=1).buffer(rnd, join_style=1).intersection(above)
    br = br.buffer(-rnd*0.8, join_style=1).buffer(rnd*0.8, join_style=1)
    half = eye + extrude(br, F1, T if (flat or mode != 'bottom') else BD)   # flat print: every part reaches the eye-side face (prints on the bed)
    # ---- top temple corner: clean fill between rim, frame top edge and the hinge housing wall
    corner_info = None
    walls = []
    for vv in np.arange(vmax-12, vmax+3, r):
        i = int((vv-HM['v0'])/r)
        if not (0 <= i < Z.shape[0]): continue
        xs = [g.x for g in ([] if Rm.exterior.intersection(box(umin-20, vv-1e-3, umin+12, vv+1e-3)).is_empty else
              [Rm.exterior.intersection(box(umin-20, vv-1e-3, umin+12, vv+1e-3)).centroid])]
        start = min(xs) if xs else umin + 3
        for j in range(Z.shape[1]-1, -1, -1):
            uu = HM['u0'] + (j+0.5)*r
            if uu > start: continue
            if start - uu > 6: break
            if not np.isnan(Z[i, j]) and Z[i, j] > FACE + 0.05: walls.append((vv, uu, start)); break
    walls = np.array(walls)
    if len(walls) > 8:
        near = walls[(walls[:, 2] - walls[:, 1]) < 3.0]
        WU = float(np.percentile(near[(near[:, 0] > vmax-8)][:, 1], 75)) + 0.10 if (near[:, 0] > vmax-8).any() else None
        if WU is not None:
            hinge_rows = walls[np.abs(walls[:, 1] - (WU-0.15)) < 1.2]
            vt = float(hinge_rows[:, 0].max()) + 0.1
            uT = np.arange(umin-14, umin+12, 0.25)
            tT = np.array([FV[np.abs(FU-x) < 0.5].max() if (np.abs(FU-x) < 0.5).any() else np.nan for x in uT])
            okT = ~np.isnan(tT); tT = np.interp(uT, uT[okT], tT[okT]); tT = np.convolve(np.pad(tT, 6, mode='edge'), np.ones(13)/13, mode='valid')
            top = lambda x: float(np.interp(x, uT, tT)) - 0.3
            vstart = vmax - 8; uend = umin + 8.3
            def corner_poly(WU, vt):
                rad = max(0.6, min(1.45, top(WU-1.5) - vt + 1.45))
                ang = np.linspace(0, np.pi/2, 12)
                arc = [(WU - rad*(1-np.cos(a)), vt - rad + rad*np.sin(a)) for a in ang]
                pts = [(WU, vstart)] + arc + [(WU-rad-0.1, top(WU-rad-0.1))] + [(x, top(x)) for x in np.arange(WU-rad+0.4, uend, 0.5)] + [(uend, vstart)]
                corner = biggest(Polygon(pts).buffer(0)).difference(LIP.buffer(1.0, join_style=1))
                w2 = unary_union([corner, Rm.difference(Rm.buffer(-0.6, join_style=1)).intersection(box(WU-3, vstart, uend, vmax+6))])
                w2 = w2.buffer(0.5, join_style=1).buffer(-0.5, join_style=1).buffer(-0.3, join_style=1).buffer(0.3, join_style=1)
                w2 = w2.intersection(corner.union(Rm.buffer(-0.01))).difference(LIP.buffer(1.0, join_style=1))
                return w2, w2.difference(free.buffer(-0.05, join_style=1).union(Rm.buffer(0.05))).area
            for step in range(6):
                w2, outside = corner_poly(WU + 0.12*step, vt - 0.12*step)
                if outside <= 0.5: break
            WU = WU + 0.12*step
            if outside > 0.5:          # still something in the way - clip to the measured free floor
                w2 = w2.intersection(free.buffer(-0.12, join_style=1).union(Rm)).buffer(-0.4, join_style=1).buffer(0.4, join_style=1)
            half = half + extrude(w2, F1, T)
            corner_info = dict(wall_u=round(WU, 2), hinge_top_v=round(vt, 2), outside_free_mm2=round(outside, 2), clipped=bool(outside > 0.5))
    # ---- clearances around the nose-pad wire (local), slits through the whole depth
    clr = None
    def addhull(q, shadow):
        nonlocal clr
        if len(q) < 4: return
        d = 0.45 if (flat or FLAT_DIL) else 0.3   # flat print has no 3D cleanup vs the slightly asymmetric wire
        q = np.vstack([q+[s_*d, 0, 0] for s_ in (-1, 1)] + [q+[0, s_*d, 0] for s_ in (-1, 1)] + [q+[0, 0, s_*d] for s_ in (-1, 1)])
        if shadow: q = np.vstack([q, q+[0.6, 0, 0], q+[0, 0, 4], q+[0.6, 0, 4]])
        h = m3d.Manifold.hull_points(q.astype(np.float32)); clr = h if clr is None else clr + h
    for v0 in np.arange(A[:, 1].min(), A[:, 1].max(), 0.4):
        q = A[(A[:, 1] >= v0-0.1) & (A[:, 1] <= v0+0.5)]
        lg = (q[:, 2] > FACE + 0.15) & (q[:, 1] > Kv - 1.0) & (q[:, 0] > 0) & (q[:, 0] < UC - 3)
        addhull(q[lg], True); addhull(q[~lg], False)
    if flat and wire_side == 'eye' and clr is not None:
        clr = clr.mirror([0, 0, 1]).translate([0, 0, F1 + T])   # wire grooves moved to the eye-side face (mirrored about the bridge mid-plane)
    half = half - extrude(SL, -4, 13) - clr
    half = max(half.decompose(), key=lambda m_: m_.volume())
    if flat:
        # ---- flat version: both eyes in one plane, eye side on the bed; heat-bend ~2.5 deg per side at the bridge afterwards
        # the left half is a mirror of the right, so also clear the LEFT wire (mirrored into right-eye coordinates)
        aos = aw[aw[:, 0] > X0 - 1.5].copy(); aos[:, 0] = 2*X0 - aos[:, 0]; B_ = loc(aos)
        cl2 = None
        for v0 in np.arange(B_[:, 1].min(), B_[:, 1].max(), 0.4):
            q = B_[(B_[:, 1] >= v0-0.1) & (B_[:, 1] <= v0+0.5)]
            if len(q) < 4: continue
            dd = 0.3
            q = np.vstack([q+[s_*dd, 0, 0] for s_ in (-1, 1)] + [q+[0, s_*dd, 0] for s_ in (-1, 1)] + [q+[0, 0, s_*dd] for s_ in (-1, 1)])
            hh = m3d.Manifold.hull_points(q.astype(np.float32)); cl2 = hh if cl2 is None else cl2 + hh
        if wire_side == 'eye': cl2 = cl2.mirror([0, 0, 1]).translate([0, 0, F1 + T])
        half = max((half - cl2).decompose(), key=lambda m_: m_.volume())
        full = half + half.mirror([1, 0, 0]).translate([2*UC, 0, 0])
        full = max(full.decompose(), key=lambda m_: m_.volume())
        full = max(full.set_tolerance(0.002).simplify(0.002).decompose(), key=lambda m_: m_.volume())
        fm = from_m(full)
        fm.vertices[:, 2] = T - fm.vertices[:, 2]; fm.invert()          # z=0 = eye-side face
        fm.vertices[:, 0] -= UC; fm.vertices[:, 1] -= fm.vertices[:, 1].min()
        os.makedirs(outdir, exist_ok=True)
        tag = 'CLIPIN' + ('_SLIM' if preset == 'slim' else '') + '_FLAT'
        ok = finalize(fm, f'{outdir}/{tag}_inner_frame_' + S['name'].title(), 1)
        ab = AP.bounds
        wrap = float(np.degrees(np.arcsin(abs(S['OD']['rear']['n'][0]))))
        info = dict(preset=preset, flat=True, bend_per_side_deg=round(wrap, 2), bridge_mode=mode, wire_grooves_on=wire_side + '_side', lip_depth=round(FACE, 2),
                    rim_width=W, rim_depth=T, groove_bottom_A=round(ab[2]-ab[0], 2), groove_bottom_B=round(ab[3]-ab[1], 2),
                    groove_circumference=round(LinearRing(resample(AP)).length, 2), print_height=round(float(fm.bounds[1][2]), 2),
                    volume_mm3=round(fm.volume, 1), files_ok=ok)
        json.dump(info, open(f'{outdir}/{tag}_measurements_' + S['name'].title() + '.json', 'w'), indent=1, default=float)
        return info, fm
    # ---- true 3D pose (wrap + tilt), mirror for the left eye, final clearance vs the real wire
    hm = from_m(half)
    Wv = c + hm.vertices[:, :1]*u + hm.vertices[:, 1:2]*v + (back - hm.vertices[:, 2:3])*n
    HW = to_m(trimesh.Trimesh(Wv, hm.faces[:, ::-1], process=False))
    fullw = HW + HW.mirror([1, 0, 0]).translate([2*X0, 0, 0])
    cw = None
    for y0 in np.arange(aw[:, 1].min(), aw[:, 1].max(), 0.4):
        for side in (aw[:, 0] < X0, aw[:, 0] >= X0):
            mm_ = (aw[:, 1] >= y0-0.1) & (aw[:, 1] <= y0+0.5) & side
            if mm_.sum() < 4: continue
            q = aw[mm_]; d = 0.25
            q = np.vstack([q+[s_*d, 0, 0] for s_ in (-1, 1)] + [q+[0, s_*d, 0] for s_ in (-1, 1)] + [q+[0, 0, s_*d] for s_ in (-1, 1)])
            hh = m3d.Manifold.hull_points(q.astype(np.float32)); cw = hh if cw is None else cw + hh
    fullw = max((fullw - cw).decompose(), key=lambda m_: m_.volume())
    fullw = max(fullw.set_tolerance(0.002).simplify(0.002).decompose(), key=lambda m_: m_.volume())
    fw = from_m(fullw)
    n0 = S['OD']['rear']['n'] + S['OS']['rear']['n']; n0 /= np.linalg.norm(n0)
    pw = fw.copy(); pw.apply_transform(trimesh.geometry.align_vectors(n0, [0, 0, 1]))
    pw.apply_translation(-np.array([pw.bounds[:, 0].mean(), pw.bounds[:, 1].mean(), pw.bounds[0, 2]]))
    os.makedirs(outdir, exist_ok=True)
    tag = 'CLIPIN' + ('_SLIM' if preset == 'slim' else '')
    ok = finalize(pw, f'{outdir}/{tag}_inner_frame_' + S['name'].title(), 1)
    ab = AP.bounds
    info = dict(preset=preset, bridge_mode=mode, lip_depth=round(FACE, 2), rim_width=W, rim_depth=T, groove_depth=GD, groove_center_behind_glued_lens=GZ,
                fit_per_side=fit, groove_bottom_A=round(ab[2]-ab[0], 2), groove_bottom_B=round(ab[3]-ab[1], 2),
                groove_circumference=round(LinearRing(resample(AP)).length, 2),
                volume_mm3=round(fw.volume, 1), corner=corner_info, files_ok=ok)
    json.dump(info, open(f'{outdir}/{tag}_measurements_' + S['name'].title() + '.json', 'w'), indent=1)
    import pickle; pickle.dump(dict(world=fw), open(f'{outdir}/../.{tag}_world.pkl', 'wb'))
    return info, fw
