# F-HEGM : place des points du capot dans la fenêtre agrandie z_langue (x0 390, y0 60, k 3, affichage /1.265)
import io, contextlib, os, sys, re, math
with contextlib.redirect_stdout(io.StringIO()): from lignes import *
import cotes_aile as G
norme = lambda v: np.asarray(v, float) / np.linalg.norm(v)
src = open(os.environ["FDW"] + "/pieces_aile_equipement.py", encoding="utf8").read()

CABRE, ROULIS = math.radians(2.3), math.radians(7.5); UR = np.array([0.0, math.sin(CABRE), math.cos(CABRE)]); _e = np.array([-math.sin(ROULIS), math.cos(ROULIS), 0.0]); EY = norme(_e - (_e @ UR) * UR); EX = np.cross(EY, UR); M3 = np.stack([EX, EY, UR], 1); OR = np.array([178.0, -4.26, -129.35])
loc = lambda P: (np.atleast_2d(np.asarray(P, float)) - OR) @ M3; mon = lambda L: OR + np.atleast_2d(np.asarray(L, float)) @ M3.T
S = 3 / 1.265
def vL(L): q = pix("hegm", np.atleast_2d(np.asarray(L, float))); return np.stack([(q[:, 0] - 3000 - 390) * S, (q[:, 1] - 1150 - 60) * S], 1)
yh = lambda x, a: np.asarray(G.y_haut(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(a, float)))).ravel()
def peau(x, a): return loc(np.stack([np.atleast_1d(x), yh(x, a), np.atleast_1d(a)], 1))
if __name__ == "__main__":
    L0 = np.array([2.0, 5.5, -10.0]); b = vL(L0)[0]
    for n, d in (("X", (1, 0, 0)), ("Y", (0, 1, 0)), ("z", (0, 0, 1))): print("px affichés par pouce", n, np.round((vL(L0 + np.array(d) * .1)[0] - b) * 10, 0))
    for z in (-1.5, -3, -5, -7, -9, -10, -11, -12, -13, -14): p = np.array([[0, 5.9, z]]); a = mon(p)[0, 2]; print("z %.1f a %.2f" % (z, a), "crête cyl", np.round(vL(p)[0]), "peau dessous", np.round(vL(peau(mon(p)[0, 0], a))[0]))
    print("ligne d'horizon de l'aile : point le plus haut de la peau, par x")
    for x in np.arange(177, 189, 1.0): a = np.linspace(-150, -132, 181); q = vL(peau(np.full(181, x), a)); i = q[:, 1].argmin(); print("x %.0f a %.1f" % (x, a[i]), np.round(q[i]))
