# -*- coding: utf-8 -*-
"""faux bpy : juste assez pour construire une piece et verifier sa forme sans ouvrir Blender (les places de calcul sont comptees)."""
import numpy as np


class _Mat:
    def __init__(s, nom): s.name = nom


class _Donnees:
    """tableau vu comme une collection Blender : foreach_set, foreach_get, len."""
    def __init__(s, n, champs): s.n, s.c = n, champs
    def __len__(s): return s.n
    def foreach_set(s, k, v): s.c[k] = np.array(v, float).ravel()
    def foreach_get(s, k, b): b[:] = np.asarray(s.c[k]).ravel()


class _Calque:
    def __init__(s, nom, n): s.name = nom; s.data = _Donnees(n, dict(uv=np.zeros(2 * n)))


class _Calques(list):
    def __init__(s, me): super().__init__(); s.me = me
    def new(s, name="UVMap"): c = _Calque(name, len(s.me.loops)); s.append(c); return c
    def __getitem__(s, k): return next(c for c in s if c.name == k) if isinstance(k, str) else super().__getitem__(k)


class Mesh:
    def __init__(s, nom): s.name = nom; s.materials = []; s.f = []; s.attributes = {}; s.from_pydata([], [], [])
    def from_pydata(s, V, E, F):
        s.f = [tuple(int(i) for i in f) for f in F]; V = np.asarray(V, float).reshape(-1, 3); n = sum(len(f) for f in s.f); s.vertices = _Donnees(len(V), dict(co=V.ravel())); s.loops = _Donnees(n, dict(vertex_index=np.array([i for f in s.f for i in f], int))); s.polygons = _Donnees(len(s.f), dict(material_index=np.zeros(len(s.f)), use_smooth=np.ones(len(s.f)))); s.corner_normals = _Donnees(n, dict(vector=np.zeros(3 * n))); s.uv_layers = _Calques(s); s.polygons.c["loop_total"] = np.array([len(f) for f in s.f], int); s.polygons.c["loop_start"] = np.r_[0, np.cumsum(s.polygons.c["loop_total"])][:-1].astype(int) if s.f else np.zeros(0, int); s.normales()
    def normales(s):
        X = s.vertices.c["co"].reshape(-1, 3); R = np.zeros((len(s.f), 3))
        for i, f in enumerate(s.f):
            p = X[list(f)]; q = np.roll(p, -1, 0); R[i] = np.cross(p - p[0], q - p[0]).sum(0)
        s.polygons.c["area"] = np.linalg.norm(R, axis=1) / 2; k = np.array([len(f) for f in s.f], int); s.polygons.c["loop_total"] = k; s.polygons.c["loop_start"] = np.r_[0, np.cumsum(k)][:-1] if len(k) else k
        s.polygons.c["normal"] = (R / np.maximum(np.linalg.norm(R, axis=1, keepdims=True), 1e-30)).ravel()
    def normals_split_custom_set(s, N): s.corner_normals.c["vector"] = np.asarray(N, float).ravel()
    def update(s, *a, **k): pass
    def validate(s, *a, **k): return False
    def copy(s):
        import copy; m = Mesh(s.name); m.__dict__.update({k: copy.deepcopy(v) for k, v in s.__dict__.items() if k not in ("uv_layers", "materials")}); m.materials = list(s.materials); m.uv_layers = _Calques(m)
        for c in s.uv_layers: d = m.uv_layers.new(name=c.name); d.data.c["uv"] = np.array(c.data.c["uv"])
        return m


class Objet(dict):
    def __init__(s, nom, data): super().__init__(); s.name, s.data, s.users_collection = nom, data, []
    def __hash__(s): return id(s)
    def __bool__(s): return True


class _Coll:
    def __init__(s, cree): s.d, s.cree = {}, cree
    def new(s, nom, *a): o = s.cree(nom, *a); s.d[nom] = o; return o
    def get(s, nom, defaut=None): return s.d.get(nom, defaut)
    def __getitem__(s, k): return s.d[k]
    def remove(s, o): s.d = {k: v for k, v in s.d.items() if v is not o}


class _O:
    pass


data = _O(); data.meshes = _Coll(Mesh); data.materials = _Coll(_Mat); data.objects = _Coll(Objet); context = _O(); context.scene = _O(); context.scene.collection = _O(); context.scene.collection.objects = _O(); context.scene.collection.objects.link = lambda o: None
