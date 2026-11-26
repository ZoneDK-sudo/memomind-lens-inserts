"""Read a MemoMind One CAD export (OBJ) and extract everything the builders need."""
import os, pickle, numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely import polygons

CACHE = os.path.join(os.path.dirname(__file__), '..', 'cache')

def parse_obj(path):
    V = []; groups = []; cur = None
    with open(path, 'rb') as f:
        for line in f:
            if line.startswith(b'v '):
                V.append(line.split()[1:4])
            elif line.startswith(b'usemtl'):
                cur = {'f': []}; groups.append(cur)
            elif line.startswith(b'f '):
                idx = [int(t.split(b'/')[0]) for t in line.split()[1:]]
                for i in range(1, len(idx) - 1):
                    cur['f'].append((idx[0], idx[i], idx[i + 1]))
    V = np.array(V, dtype=float)
    for g in groups: g['f'] = np.array(g['f'], dtype=np.int64).reshape(-1, 3) - 1
    return V, groups

def plane_fit(p):
    c = p.mean(0); n = np.linalg.svd(p - c)[2][2]
    if n[2] < 0: n = -n
    return c, n

def local_frame(V, G, gi):
    p = V[np.unique(G[gi]['f'])]; c, n = plane_fit(p)
    u = np.cross([0, 1, 0], n); u /= np.linalg.norm(u); v = np.cross(n, u)
    h = (p - c) @ n
    return dict(c=c, n=n, u=u, v=v, back=float(h.min()), front=float(h.max()))

def identify(V, G):
    info = []
    for i, g in enumerate(G):
        if len(g['f']) == 0: continue
        p = V[np.unique(g['f'])]; info.append((i, p.min(0), p.max(0), p.max(0) - p.min(0)))
    frame = [i for i, mn, mx, e in info if e[0] > 120 and e[1] > 30 and e[2] < 30]
    arm = [i for i, mn, mx, e in info if 24 < e[0] < 29 and 13 < e[1] < 18 and 13 < e[2] < 18]
    lens = [i for i, mn, mx, e in info if 44 < e[0] < 66 and 28 < e[1] < 50 and e[2] < 8 and i not in frame]
    allp = np.vstack([V[np.unique(G[i]['f'])] for i in frame])
    xmid = (allp[:, 0].min() + allp[:, 0].max()) / 2
    L = {'OD': [], 'OS': []}
    for i in lens:
        p = V[np.unique(G[i]['f'])]; c, n = plane_fit(p)
        L['OD' if c[0] < xmid else 'OS'].append((float(c @ n), i))
    for s in L: L[s].sort()
    assert len(arm) == 1 and all(len(L[s]) >= 2 for s in L), 'unexpected part layout'
    return dict(frame=frame, arm=arm[0], lens_all=lens, xmid=xmid,
                rear={s: L[s][0][1] for s in L}, front={s: L[s][-1][1] for s in L})

def _hole(V, G, groups, fr, sel, side):
    F = np.vstack([G[g]['f'] for g in groups]); T = V[F]
    T = T[side(T.mean(1))]; H = (T - fr['c']) @ fr['n']; T = T[sel(H)] - fr['c']
    P = np.stack([T @ fr['u'], T @ fr['v']], -1)
    d1 = P[:, 1] - P[:, 0]; d2 = P[:, 2] - P[:, 0]; a = 0.5 * np.abs(d1[:, 0]*d2[:, 1] - d1[:, 1]*d2[:, 0])
    U = unary_union(list(polygons(P[a > 1e-9]))).buffer(0.01).buffer(-0.01)
    hs = [Polygon(r) for g in (U.geoms if U.geom_type == 'MultiPolygon' else [U]) for r in g.interiors]
    hs = [h for h in hs if h.distance(Point(0, 0)) < 5]
    return max(hs, key=lambda h: h.area)

def smooth_outline(p):
    return p.buffer(0.3, join_style=1).buffer(-0.6, join_style=1).buffer(0.3, join_style=1)

def load_style(name, obj_path):
    """Parse + analyse one frame style (cached)."""
    os.makedirs(CACHE, exist_ok=True)
    cp = os.path.join(CACHE, f'{name}.pkl')
    if os.path.exists(cp):
        return pickle.load(open(cp, 'rb'))
    V, G = parse_obj(obj_path); ids = identify(V, G); xm = ids['xmid']
    S = dict(name=name, obj=obj_path, V=V, G=G, ids=ids)
    for s in ('OD', 'OS'):
        side = (lambda cen: cen[:, 0] < xm) if s == 'OD' else (lambda cen: cen[:, 0] > xm)
        rf = local_frame(V, G, ids['rear'][s]); ff = local_frame(V, G, ids['front'][s])
        rf['pocket'] = _hole(V, G, ids['frame'], rf, lambda H: H.min(1) < rf['back'] - 0.02, side)
        ff['opening'] = _hole(V, G, ids['frame'], ff, lambda H: H.max(1) > ff['front'] + 0.02, side)
        S[s] = dict(rear=rf, front=ff)
    # true mirror plane from the two pockets
    cs = []
    for s in ('OD', 'OS'):
        rf = S[s]['rear']; cc = np.array(rf['pocket'].centroid.coords[0])
        cs.append(rf['c'] + cc[0]*rf['u'] + cc[1]*rf['v'])
    S['X0'] = float((cs[0][0] + cs[1][0]) / 2)
    pickle.dump(S, open(cp, 'wb'))
    return S

def to_local(S, P, side='OD', which='rear'):
    fr = S[side][which]; q = P - fr['c']
    return np.stack([q @ fr['u'], q @ fr['v'], fr['back'] - q @ fr['n']], -1)

def heightmap(S, u0, u1, v0, v1, r=0.25):
    """Max 'h' (how far a part reaches back toward the eye) per (u,v) cell, OD side, lenses excluded."""
    V, G, ids = S['V'], S['G'], S['ids']
    pts = []
    for i in range(len(G)):
        if i in ids['lens_all'] or len(G[i]['f']) == 0: continue
        T = V[G[i]['f']]
        for w in ([1,0,0],[0,1,0],[0,0,1],[1/3,1/3,1/3],[.5,.5,0],[0,.5,.5],[.5,0,.5]):
            pts.append(np.einsum('k,nkd->nd', np.array(w), T))
    P = np.vstack(pts); P = P[P[:, 0] < S['X0'] + 1]
    L = to_local(S, P); m = (L[:,0]>u0)&(L[:,0]<u1)&(L[:,1]>v0)&(L[:,1]<v1)&(L[:,2]>-6); L = L[m]
    ug = np.arange(u0, u1, r); vg = np.arange(v0, v1, r); Z = np.full((len(vg), len(ug)), np.nan)
    iu = ((L[:,0]-u0)/r).astype(int); iv = ((L[:,1]-v0)/r).astype(int)
    ok = (iu>=0)&(iu<len(ug))&(iv>=0)&(iv<len(vg))
    order = np.argsort(L[ok, 2])
    Z[iv[ok][order], iu[ok][order]] = L[ok, 2][order]
    return dict(Z=Z, u0=u0, v0=v0, r=r)

def rear_face(S):
    """How far the frame's flat rear face sits behind the glued rear lens (= depth of the lip)."""
    if 'FACE' in S: return S['FACE']
    from shapely.geometry import Point
    P = smooth_outline(S['OD']['rear']['pocket']); umin, vmin, umax, vmax = P.bounds
    HM = heightmap(S, umin-4, umax+4, vmin-4, vmax+4, 0.25); Z = HM['Z']
    ring = P.buffer(2.2).difference(P.buffer(0.8)); vals = []
    for i in range(Z.shape[0]):
        for j in range(Z.shape[1]):
            z = Z[i, j]
            if not np.isnan(z) and ring.contains(Point(HM['u0']+(j+.5)*.25, HM['v0']+(i+.5)*.25)): vals.append(z)
    S['FACE'] = float(np.percentile(vals, 75))
    return S['FACE']
