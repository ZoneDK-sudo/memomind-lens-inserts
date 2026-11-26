"""Mesh / polygon helpers shared by all builders."""
import numpy as np, trimesh, manifold3d as m3d
from shapely.geometry import Polygon, LinearRing, box, MultiPoint
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

def to_m(tm):
    return m3d.Manifold(m3d.Mesh(vert_properties=np.asarray(tm.vertices, np.float32),
                                 tri_verts=np.asarray(tm.faces, np.uint32)))

def from_m(mf):
    mm = mf.to_mesh()
    return trimesh.Trimesh(mm.vert_properties[:, :3].astype(float), mm.tri_verts, process=False)

def extrude(poly, z0, z1):
    acc = None
    for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
        if g.is_empty or g.area < 1e-6 or g.geom_type != 'Polygon':
            continue
        tm = trimesh.creation.extrude_polygon(g, z1 - z0); tm.apply_translation([0, 0, z0])
        mf = to_m(tm); acc = mf if acc is None else acc + mf
    return acc

def biggest(g):
    return max((g.geoms if hasattr(g, 'geoms') else [g]), key=lambda x: x.area)

def resample(poly, step=0.25, smooth=3):
    r = np.array(poly.exterior.coords)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))]
    s = np.linspace(0, seg[-1], int(seg[-1] / step), endpoint=False)
    p = np.stack([np.interp(s, seg, r[:, 0]), np.interp(s, seg, r[:, 1])], -1)
    for _ in range(smooth):
        p = 0.25 * np.roll(p, 1, 0) + 0.5 * p + 0.25 * np.roll(p, -1, 0)
    if not LinearRing(p).is_ccw:
        p = p[::-1]
    return p

def normals2d(pts):
    t = np.roll(pts, -1, 0) - np.roll(pts, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]
    return np.stack([t[:, 1], -t[:, 0]], -1)

def loft(pts, prof):
    """Sweep a closed (d,z) profile along a CCW outline, d measured along the outward normal."""
    N = normals2d(pts); n_ = len(pts); k = len(prof)
    verts = np.array([[*(pts[i] + d * N[i]), z] for (d, z) in prof for i in range(n_)]); F = []
    for j in range(k):
        j2 = (j + 1) % k
        for i in range(n_):
            i2 = (i + 1) % n_; a, b, c, d = j*n_+i, j*n_+i2, j2*n_+i2, j2*n_+i
            F += [[a, b, c], [a, c, d]]
    m = trimesh.Trimesh(verts, np.array(F), process=True)
    if m.volume < 0: m.invert()
    assert m.is_watertight
    return to_m(m)

def text_polys(s, size):
    tp = TextPath((0, 0), s, size=size, prop=FontProperties(family='DejaVu Sans', weight='bold'))
    polys = sorted([Polygon(p) for p in tp.to_polygons() if len(p) > 2], key=lambda p: -p.area)
    res = []
    for p in polys:
        for i, r in enumerate(res):
            if r.contains(p): res[i] = r.difference(p); break
        else: res.append(p)
    return unary_union(res)

def engrave(solid, text, size, cx, cy, ztop, depth):
    tp = text_polys(text, size); b = tp.bounds
    tp = affinity.translate(tp, cx - (b[0]+b[2])/2, cy - (b[1]+b[3])/2)
    return solid - extrude(tp, ztop - depth, ztop + 0.01)

def finalize(mesh, path_noext, bodies=None):
    """Clean, export STL+3MF and verify the reloaded files are closed solids (tries a few merge tolerances)."""
    for digits in (4, 5, 6, None):
        m = mesh.copy()
        if digits is not None:
            m.merge_vertices(digits_vertex=digits)
            m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
        res = {}
        for ext in ('stl', '3mf'):
            m.export(f'{path_noext}.{ext}')
            chk = trimesh.load(f'{path_noext}.{ext}', force='mesh')
            _, cnt = np.unique(chk.edges_sorted, axis=0, return_counts=True)
            nb = len(chk.split())
            res[ext] = bool(chk.is_watertight and (cnt == 2).all() and (bodies is None or nb == bodies))
        if all(res.values()):
            return res
    # last resort: separate vertices that touch at the same position (knife-edge contacts) by a few microns
    m = mesh.copy(); key = np.round(m.vertices, 5)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    dup = np.where(cnt[inv] > 1)[0]
    if len(dup):
        vf = m.vertex_faces
        for vi in dup:
            fs = [f for f in vf[vi] if f >= 0]
            if fs:
                cen = m.triangles_center[fs].mean(0); d = cen - m.vertices[vi]
                m.vertices[vi] += 0.01 * d / (np.linalg.norm(d) + 1e-12)
    res = {}
    for ext in ('stl', '3mf'):
        m.export(f'{path_noext}.{ext}')
        chk = trimesh.load(f'{path_noext}.{ext}', force='mesh')
        _, cnt2 = np.unique(chk.edges_sorted, axis=0, return_counts=True)
        res[ext] = bool(chk.is_watertight and (cnt2 == 2).all() and (bodies is None or len(chk.split()) == bodies))
    return res
