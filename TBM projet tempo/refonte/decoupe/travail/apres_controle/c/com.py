# outils communs du controleur (lecture seule)
import json, os, glob, struct
import numpy as np
W = "H:/TBM 980/TBM 960/TBM projet tempo"
A = W + "/refonte/avion"; J = A + "/projet"; REF = A + "/reference_model"
PK = J + "/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez"
MODS = ["FUSELAGE", "EMPENNAGE", "PORTES", "CABINE"]
DT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
class G:
    def __init__(s, path):
        s.path = path; s.d = json.load(open(path, encoding="utf-8"))
        s.dir = os.path.dirname(path); s._b = {}
        s.nodes = s.d.get("nodes", []); s.par = {}
        for i, n in enumerate(s.nodes):
            for c in n.get("children", []): s.par[c] = i
    def buf(s, i):
        if i not in s._b: s._b[i] = open(os.path.join(s.dir, s.d["buffers"][i]["uri"]), "rb").read()
        return s._b[i]
    def acc(s, i):
        a = s.d["accessors"][i]; v = s.d["bufferViews"][a["bufferView"]]; t = DT[a["componentType"]]; n = NC[a["type"]]
        off = v.get("byteOffset", 0) + a.get("byteOffset", 0); st = v.get("byteStride", 0) or t().itemsize * n; b = s.buf(v["buffer"])
        cnt = a["count"]
        raw = np.frombuffer(b, np.uint8, count=st * (cnt - 1) + t().itemsize * n, offset=off)
        if st == t().itemsize * n: return raw.view(t).reshape(cnt, n)
        idx = (np.arange(cnt)[:, None] * st + np.arange(t().itemsize * n)[None, :]).ravel()
        return raw[idx].view(t).reshape(cnt, n)
    def name(s, i): return s.nodes[i].get("name", "#%d" % i)
    def pname(s, i): return s.name(s.par[i]) if i in s.par else None
    def names(s): return [s.name(i) for i in range(len(s.nodes))]
    def prims(s, ni):
        n = s.nodes[ni]
        if "mesh" not in n: return []
        return s.d["meshes"][n["mesh"]]["primitives"]
    def matname(s, p): return s.d["materials"][p["material"]]["name"] if "material" in p else None
    def tri(s, p):
        """indices (m,3) et BaseVertexLocation applique (extension MSFS)"""
        idx = s.acc(p["indices"]).ravel().astype(np.int64)
        ex = p.get("extras", {}).get("ASOBO_primitive", {})
        if ex:
            st = ex.get("StartIndex", 0); pc = ex.get("PrimitiveCount"); bv = ex.get("BaseVertexIndex", 0)
            if pc is not None: idx = idx[st:st + 3 * pc]
            idx = idx + bv
        return idx.reshape(-1, 3)
def qmat(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def trs(t, r, sc):
    M = np.eye(4); M[:3, :3] = qmat(r) * np.array(sc)[None, :]; M[:3, 3] = t; return M
def local(g, i, over=None):
    n = g.nodes[i]
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    t = n.get("translation", [0,0,0]); r = n.get("rotation", [0,0,0,1]); sc = n.get("scale", [1,1,1])
    if over and i in over:
        o = over[i]; t = o.get("translation", t); r = o.get("rotation", r); sc = o.get("scale", sc)
    return trs(t, r, sc)
def world(g, i, over=None, memo=None):
    if memo is not None and i in memo: return memo[i]
    M = local(g, i, over)
    if i in g.par: M = world(g, g.par[i], over, memo) @ M
    if memo is not None: memo[i] = M
    return M
def anim(g, a):
    """{(noeud, chemin): (temps, valeurs)}"""
    out = {}
    for ch in a["channels"]:
        sm = a["samplers"][ch["sampler"]]; t = g.acc(sm["input"]).ravel().astype(float); v = g.acc(sm["output"]).astype(float)
        ct = g.d["accessors"][sm["output"]]["componentType"]
        if ct == 5122: v = np.maximum(v / 32767.0, -1)
        out[(ch["target"]["node"], ch["target"]["path"])] = (t, v, sm.get("interpolation", "LINEAR"))
    return out
def lod(mod, k, root=None):
    return G("%s/TBM960_%s_LOD%d.gltf" % (root or J + "/model_jeu", mod, k))
