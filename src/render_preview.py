"""Preview images: fitted (wearer side) + close-ups, using the CAD model."""
import pickle, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
def preview(S, fw, out, title):
    V, G, ids = S['V'], S['G'], S['ids']
    fig = plt.figure(figsize=(18, 10)); gs = fig.add_gridspec(2, 2)
    X0 = S['X0']; allf = np.vstack([V[np.unique(G[g]['f'])] for g in ids['frame']])
    xmin, xmax = allf[:, 0].min(), allf[:, 0].max(); ymin, ymax = allf[:, 1].min(), allf[:, 1].max()
    def draw(ax, xl, yl, t):
        for g in ids['frame']:
            T = V[G[g]['f']][:, :, :2].copy(); T[:, :, 0] *= -1
            ax.add_collection(PolyCollection(T, facecolor='0.83', edgecolor='none', alpha=.5))
        T = fw.vertices[fw.faces][:, :, :2].copy(); T[:, :, 0] *= -1
        ax.add_collection(PolyCollection(T, facecolor='k', edgecolor='none', alpha=.65))
        T = V[G[ids['arm']]['f']][:, :, :2].copy(); T[:, :, 0] *= -1
        ax.add_collection(PolyCollection(T, facecolor='m', edgecolor='none', alpha=.8))
        ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect('equal'); ax.set_axis_off(); ax.set_title(t)
    draw(fig.add_subplot(gs[0, :]), (-xmax-2, -xmin+2), (ymin-2, ymax+2), title + ' - fitted, wearer side (magenta = nose-pad arms)')
    draw(fig.add_subplot(gs[1, 0]), (-xmax+6, -xmax+38), (ymax-26, ymax+2), 'Top temple corner')
    draw(fig.add_subplot(gs[1, 1]), (-X0-15, -X0+15), (ymax-28, ymax+2), 'Nose bridge')
    plt.tight_layout(); plt.savefig(out, dpi=70); plt.close(fig)

def trace_preview(stl, out, title):
    import trimesh
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    m = trimesh.load(stl); m.apply_translation(-m.bounds.mean(0))
    fig = plt.figure(figsize=(10, 5)); ax = fig.add_subplot(111, projection='3d')
    L = np.array([0.3, 0.4, 0.85]); L /= np.linalg.norm(L)
    T = m.vertices[m.faces]; s = np.clip(m.face_normals @ L, 0, 1)*0.6 + 0.3
    ax.add_collection3d(Poly3DCollection(T, facecolors=np.c_[s*.35, s*.55, s*.9], edgecolor='none'))
    ax.set_xlim(-70, 70); ax.set_ylim(-70, 70); ax.set_zlim(-20, 20); ax.view_init(55, -75); ax.set_axis_off(); ax.set_title(title)
    plt.tight_layout(); plt.savefig(out, dpi=70); plt.close(fig)
