# -*- coding: utf-8 -*-
"""superpose.py : aretes vives de la forme basse projetees sur les photos d'origine (memes positions d'appareil que les releves), lignes cachees retirees. Sert a voir ce qui n'est pas a sa place.
python superpose.py N:bandeau A:gmc …  ->  travail/ref/s_<photo>_<vue>.jpg"""
import sys
sys.dont_write_bytecode = True
from redresse import *
import essai as ES, construit as CN
from PIL import ImageDraw
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/ref/"
VUES = dict(bandeau=("bandeau", -470, 470, -30, 60), gauche=("bandeau", -400, -110, -30, 62), gmc=("bandeau", -130, 160, -32, 55), droite=("bandeau", 140, 470, -32, 60), logement=("bandeau", 150, 400, -32, 60), ecran_g=("ecran", -492, -160, -118, 140), ecran_c=("ecran", -166, 166, -118, 140), ecran_d=("ecran", 160, 492, -118, 140), homesafe=("bandeau", -70, 70, 55, 125), md=("bandeau", -345, -170, -32, 60))


def prof(c, P):
    M = R.from_rotvec(c[3:6]).as_matrix() @ S0; return ((P - c[:3]) @ M.T)[:, 2]


def aretes(o, ang=22):
    """Segments vifs (H, pouces) d'un objet : pli de plus de ang degres, ou bord libre."""
    v = o.piece.v; k = np.round(v / 2e-3).astype(np.int64); u, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); E = {}; W = v @ o.M[:3, :3].T + o.M[:3, 3]
    for f in o.piece.f:
        a = v[f[0]]; n = sum(np.cross(v[f[i]] - a, v[f[i + 1]] - a) for i in range(1, len(f) - 1)); l = np.linalg.norm(n)
        if l < 1e-9: continue
        n = n / l
        for i, j in zip(f, list(f[1:]) + [f[0]]):
            a, b = inv[i], inv[j]
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((n, i, j))
    c = math_cos = np.cos(np.radians(ang)); return [(W[x[0][1]], W[x[0][2]]) for x in E.values() if len(x) != 2 or x[0][0] @ x[1][0] < c]


def fait(k, vue, larg=1900):
    plan, u0, u1, v0, v1 = VUES[vue]; c = CAM[k]; A_ = photo(k); g = np.array([(u, v) for u in np.linspace(u0, u1, 20) for v in np.linspace(v0, v1, 8)]); q = proj(c, H2P(pt(plan, -g[:, 0] / 25.4, g[:, 1], 0))); q = q[(q[:, 0] > -200) & (q[:, 0] < A_.shape[1] + 200) & (q[:, 1] > -200) & (q[:, 1] < A_.shape[0] + 200)]
    if not len(q): print(k, vue, "hors de la photo"); return
    a0, b0 = np.maximum(np.floor(q.min(0)), 0).astype(int); a1, b1 = np.minimum(np.ceil(q.max(0)), (A_.shape[1], A_.shape[0])).astype(int); s = min(larg / (a1 - a0), 1400 / (b1 - b0)); w, h = int((a1 - a0) * s), int((b1 - b0) * s)
    im = Image.fromarray(A_[b0:b1, a0:a1].clip(0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS); m = np.asarray(im, np.float32); g_ = 105 / max(np.median(m), 1); im = Image.fromarray((255 * np.clip(m / 255 * min(g_, 4), 0, 1) ** .9).astype(np.uint8)); zb = np.full((h, w), 1e9)
    P_ = lambda X: ((proj(c, H2P(X)) - (a0, b0)) * s, prof(c, H2P(X)))
    for o in OBJ:
        W = o.piece.v @ o.M[:3, :3].T + o.M[:3, 3]; p, z = P_(W)
        for f in o.piece.f:
            for i in range(1, len(f) - 1):
                t = p[[f[0], f[i], f[i + 1]]]; d = z[[f[0], f[i], f[i + 1]]]; x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int) + 1; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
                if x0 >= x1 or y0 >= y1 or d.min() < 1: continue
                D = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
                if abs(D) < 1e-9: continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); l1 = ((X - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (Y - t[0, 1])) / D; l2 = ((t[1, 0] - t[0, 0]) * (Y - t[0, 1]) - (X - t[0, 0]) * (t[1, 1] - t[0, 1])) / D; e = (l1 > -1e-6) & (l2 > -1e-6) & (l1 + l2 < 1 + 1e-6)
                if e.any(): q_ = d[0] + l1 * (d[1] - d[0]) + l2 * (d[2] - d[0]); B_ = zb[y0:y1, x0:x1]; B_[e] = np.minimum(B_[e], q_[e])
    a = np.asarray(im).copy()
    for o, S in ARETES:
        for p0, p1 in S:
            p, z = P_(np.array([p0, p1])); n = int(np.linalg.norm(p[1] - p[0]) * 1.5) + 2
            if n > 6000 or z.min() < 1: continue
            t = np.linspace(0, 1, n)[:, None]; q = p[0] + t * (p[1] - p[0]); zz = z[0] + t[:, 0] * (z[1] - z[0]); i = np.floor(q).astype(int); e = (i[:, 0] >= 1) & (i[:, 0] < w - 1) & (i[:, 1] >= 1) & (i[:, 1] < h - 1); i, zz = i[e], zz[e]
            if len(i): v_ = zz < zb[i[:, 1], i[:, 0]] + .035; i = i[v_]; a[i[:, 1], i[:, 0]] = (0, 255, 120) if "VERRE" not in o.name else (255, 60, 220)
    m = np.vstack([np.asarray(im), a]) if h < 700 else a; Image.fromarray(m).save(Z + "s_%s_%s.jpg" % (k, vue), quality=90); print("s_%s_%s.jpg" % (k, vue), m.shape, flush=True)


if __name__ == "__main__":
    CN.HAUTES = False; CN.construit(); OBJ = [o for o in ES.OBJ if o.ou == "BAS" and "_LUM" not in o.name]; ARETES = [(o, aretes(o)) for o in OBJ]
    for q in sys.argv[1:]: fait(*q.split(":"))
