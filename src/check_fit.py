"""Collision check of a part (in glasses coordinates) against every non-lens part of the CAD model."""
import numpy as np, trimesh
def check(S, fw):
    V, G, ids = S['V'], S['G'], S['ids']; lo, hi = fw.bounds; res = {}
    for gi in range(len(G)):
        if gi in ids['lens_all'] or len(G[gi]['f']) == 0: continue
        p = V[np.unique(G[gi]['f'])]; p = p[np.all((p > lo-0.3) & (p < hi+0.3), axis=1)]
        if not len(p): continue
        d = trimesh.proximity.signed_distance(fw, p)
        res[gi] = float(d.max())
    frame_pen = max(res[g] for g in ids['frame'] if g in res)
    others = {g: v for g, v in res.items() if g not in ids['frame']}
    worst_other = max(others.values()) if others else -9
    arm_gap = -res.get(ids['arm'], -9)
    return dict(frame_max_penetration=round(frame_pen, 3), other_parts_max_penetration=round(worst_other, 3),
                arm_clearance=round(arm_gap, 3), ok=bool(frame_pen < 0.13 and worst_other < 0.02))
