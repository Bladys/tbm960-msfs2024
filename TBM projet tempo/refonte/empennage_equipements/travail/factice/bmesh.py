"""faux bmesh : ce que la fonction champ() de la queue demande (sommets seuls, faces a retourner)."""
import numpy as np


class _V:
    def __init__(s, i, n): s.index, s.link_faces = i, [0] * n


class _F(list):
    def ensure_lookup_table(s): pass


class _BM:
    def from_mesh(s, me): s.me = me; n = np.bincount(me.loops.c["vertex_index"].astype(int), minlength=len(me.vertices)); s.verts = [_V(i, k) for i, k in enumerate(n)]; s.faces = _F(range(len(me.f)))
    def to_mesh(s, me): pass
    def free(s): pass


def new(): return _BM()


class ops:
    @staticmethod
    def delete(bm, geom, context):
        me = bm.me; mort = {v.index for v in geom}; g = np.array([i not in mort for i in range(len(me.vertices))]); n = np.cumsum(g) - 1; X = me.vertices.c["co"].reshape(-1, 3)[g]; me.f = [tuple(int(n[i]) for i in f) for f in me.f]; me.vertices.n = len(X); me.vertices.c["co"] = X.ravel(); me.loops.c["vertex_index"] = np.array([i for f in me.f for i in f], int)

    @staticmethod
    def reverse_faces(bm, faces):
        me = bm.me; o = np.r_[0, np.cumsum([len(f) for f in me.f])]; uv = me.uv_layers[0].data.c["uv"].reshape(-1, 2); N = me.corner_normals.c["vector"].reshape(-1, 3)
        for i in faces: me.f[i] = me.f[i][::-1]; q = slice(o[i], o[i + 1]); uv[q] = uv[q][::-1].copy(); N[q] = -N[q][::-1].copy()
        me.loops.c["vertex_index"] = np.array([i for f in me.f for i in f], int); me.normales()
