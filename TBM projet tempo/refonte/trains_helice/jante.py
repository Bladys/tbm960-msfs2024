"""Matiere moyenne (occlusion, rugosite, metal, couleur) des jantes, par couronne de rayon, face exterieure et face interieure."""
from pbr import *
from pbr import _ech
def couronnes(mod, noeud, pas, livree="RAYSTUDIO_N530VX", temps=None):
    S = [s for s in charge_pbr([mod], temps) if s["noeud"].startswith(noeud)]; v = np.concatenate([s["V"].reshape(-1, 3) for s in S]); c = (v.min(0) + v.max(0)) / 2; print("##", mod, noeud, "axe", c.round(3), "materiaux", {s["mat"] for s in S})
    for s in S:
        V = s["V"]; g = V.mean(1); N = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); a = np.linalg.norm(N, axis=1) / 2 + 1e-12; n = N / (2 * a)[:, None]; r = np.hypot(g[:, 1] - c[1], g[:, 2] - c[2]); uv = s["UV"].mean(1)
        if uv is None: print("cles", s.keys()); return
        A = _ech(s["alb"], uv, livree, (1, 1, 1, 1)); C = _ech(s["comp"], uv, livree, (1, 1, 0, 1))
        for signe, nom in ((1, "cote +x"), (-1, "cote -x")):
            for r0, r1 in zip(pas[:-1], pas[1:]):
                m = (r >= r0) & (r < r1) & (n[:, 0] * signe > .5)
                if a[m].sum() > 2e-5: w = a[m] / a[m].sum(); print(f"  {nom} r {1e3*r0:4.0f}-{1e3*r1:4.0f} mm  aire {1e4*a[m].sum():6.1f} cm2  occl {(C[m,0]*w).sum():.2f} rugo {(C[m,1]*w).sum():.2f} metal {(C[m,2]*w).sum():.2f}  couleur {(255*(A[m,:3]*w[:,None]).sum(0)).round(0).astype(int).tolist()}  x {g[m,0].min():.3f}..{g[m,0].max():.3f}")
couronnes("TRAIN_GAUCHE", "ROUE_G", [0, .02, .04, .06, .08, .095, .11, .125, .14, .17, .21, .23])
couronnes("TRAIN", "ROUE_DETAIL", [0, .015, .03, .045, .06, .07, .08, .1, .13, .16, .19])
