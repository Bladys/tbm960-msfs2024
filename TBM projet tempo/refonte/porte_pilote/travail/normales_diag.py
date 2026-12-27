import sys, os
sys.dont_write_bytecode = True
SF, src = sys.argv[sys.argv.index("--") + 1:][:2]; os.environ.setdefault("PP_CACHE", "1")
for p in (os.path.dirname(SF), SF): sys.path.insert(0, p)
import bpy, numpy as np
import fonte as C, pieces_fus_porte_pilote as M
from geo import VERS_BLENDER, IN
bpy.ops.wm.open_mainfile(filepath=src); M.trous_(); R = VERS_BLENDER[:3, :3]
def lit(o):
    me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); return V.reshape(-1, 3) / IN @ R, F_.reshape(-1, 3)
def diag(nom, f, ca, refait):
    o = bpy.data.objects[nom]; V, F_ = lit(o)
    if refait: o.data = o.data.copy(); M.normales_(o, 50.0, refait)
    me = o.data; N = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", N); N = (N.reshape(-1, 3) @ R).reshape(-1, 3, 3); T = V[F_]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(n, axis=1) / 2; n /= np.maximum(2 * A, 1e-12)[:, None]; c = T.mean(1)[:, None] - T; l = np.linalg.norm(c, axis=2, keepdims=True); Q = T + c * np.minimum(.30, .12 / np.maximum(l, 1e-9)); G = C.gradient(f, Q.reshape(-1, 3), .02).reshape(-1, 3, 3); G *= np.sign((G * n[:, None]).sum(2))[..., None]
    e = np.degrees(np.arccos(np.clip((G * N).sum(2), -1, 1))); vis = ~ca(V)[F_].all(1); co = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2).max(1); w = np.where(vis & (co > .25), e.max(1), 0); print("%s : corps dont une normale s'ecarte de la surface de plus de 15 / 25 / 40 degres : %d / %d / %d triangles ; aire %.1f / %.1f / %.1f in2 ; sommets %d" % (nom, *[(w > s).sum() for s in (15, 25, 40)], *[A[w > s].sum() for s in (15, 25, 40)], len(np.unique(np.c_[F_.ravel(), np.round(N.reshape(-1, 3) * 1000)].astype(int), axis=0)))); return V, F_, N, G, e, w, A, T
if __name__ == "__main__":
    for nom, f, ca, s in (("PP_GARNITURE_HAUT", M.f_haut, M.cache_haut, M.redresse), ("PP_GARNITURE_BAS", M.f_bas, M.cache_bas, None), ("PP_ACCOUDOIR", M.f_acc, M.cache_acc, None)):
        diag(nom, f, ca, s or (lambda o, N: N)); [diag(nom, f, ca, M.exactes_(f, s, c)) for c in (180, 60, 50)]; V, F_, N, G, e, w, A, T = diag(nom, f, ca, M.exactes_(f, s)); k = np.argsort(-w * np.sqrt(A)); pris = []
        for i in k:
            if len(pris) >= 0: break
            c = T[i].mean(0)
            if all(np.linalg.norm(c - q) > .7 for q in pris): pris.append(c); print("      %.0f deg, aire %.3f, centre %s, sommets %s" % (w[i], A[i], np.round(c, 2), np.round(T[i], 2).tolist()))
