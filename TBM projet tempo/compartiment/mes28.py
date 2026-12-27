import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
import numpy as np
np.set_printoptions(precision=2, suppress=True, linewidth=180)
exec(open("mes27.py", encoding="utf-8").read().split("TH = ")[0].split("# ---- arceau")[1].split("\n", 1)[1])
R0 = .72
def dedans(im, P, X):
    """bord exterieur -> axe : decalage vers le centre du moteur d'un rayon de tube projete."""
    P = np.array(P, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; n *= np.sign(n[:, 1:2]); k = np.array([1 / M.diametre(im, (0, 0), (1, 0), x) for x in X]); return P + n * (R0 * k)[:, None]
g = lambda th, R=12.7, s=35.66: np.c_[R * np.cos(np.radians(th)), R * np.sin(np.radians(th)), np.full(len(th), s)]
for it in range(3):
    ang = lambda L: np.linspace(46, 86, len(L))
    C = {im: dedans(im, L["ext"], g(ang(L["ext"]))) for im, L in B.items()}
    for im, L in B.items():
        P = np.array(L["ei"], float); C[im] = np.vstack([C[im][:0], C[im]])
K0 = g(np.array([40, 50, 58, 66, 76, 90.]))
for lisse, prior in ((.06, .02), (.03, .02), (.06, .05), (.12, .02)):
    K, e = M.courbe(C, K0, lisse=lisse, prior=prior); print("lisse", lisse, "prior", prior, {a: round(b, 1) for a, b in e.items()})
    print("  ", " ".join("(%.1f %.1f %.1f | r %.1f a %.0f)" % (*q, np.hypot(q[0], q[1]), np.degrees(np.arctan2(q[1], q[0]))) for q in K))
