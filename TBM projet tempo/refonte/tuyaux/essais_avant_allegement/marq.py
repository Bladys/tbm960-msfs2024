import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "refonte/tuyaux/essais"); from atelier import *
sys.path.insert(0, MOI + "banc/avion/src"); sys.modules.pop("pieces_alentour", None); import pieces_alentour as PA
L = []; s0 = PA._silicone
def sil(pts, r, *a, **k): q = s0(pts, r, *a, **k); L.append((r, q[1])); return q
PA._silicone = sil; PA.durites_arriere(); r, P = L[1]; P = np.asarray(P); d = longueur(P); print(r, len(P), d[-1])
v = "877"; 
for t in np.arange(0, d[-1], .5):
    p = np.array([np.interp(t, d, P[:, i]) for i in range(3)]); q = H2S(p[None]); px = pix(v, q)[0][0]; print(round(t, 1), q[0].round(2), px.round(0))
print("---")
at = lambda t: np.array([np.interp(t, d, P[:, i]) for i in range(3)])
import neuf2 as N2
O = H2S  # H -> (x,y,s)
cam = None
for c, l in ((7.9, 2.4), (8.3, 2.4), (9.5, 2.6)):
    a, b, m = at(c - l / 2), at(c + l / 2), at(c); t = norme(b - a); 
    o0, dd = rayon("877", pix("877", H2S(m[None]))[0][0]); w = np.array([-dd[0], -dd[1], dd[2]]); w = norme(w - (w @ t) * t)      # vers l'oeil, repere H
    y = np.cross(w, t); lat = [round(float((at(c + k) - m) @ y), 3) for k in np.linspace(-l / 2, l / 2, 7)]; print(c, "o", H2S((m + w * r)[None])[0].round(3), "n", w.round(4), "x", t.round(4), "-x", (-t).round(4), "ecart lateral", lat)
Q = PA._q2(); H = Q @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]]); A = H @ rot("Z", 1.87)
o = (A @ np.array([.62, 4.9, 6.685, 1]))[:3]; print("actionneur o", H2S(o[None])[0].round(3), "n", A[:3, 2].round(4), "x", A[:3, 1].round(4), "autre", A[:3, 0].round(4), "det", np.linalg.det(A[:3, :3]))
print("+++")
for i, nom in ((0, "A"), (1, "B")):
    r, P = L[i]; P = np.asarray(P); d = longueur(P)
    for t in np.arange(6, d[-1], 1.0):
        p = at0 = np.array([np.interp(t, d, P[:, k]) for k in range(3)]); T = norme(np.array([np.interp(t + .2, d, P[:, k]) for k in range(3)]) - p); q = H2S(p[None])[0]; o_, dd = rayon("877", pix("877", q[None])[0][0]); w = np.array([dd[0], dd[1], -dd[2]]); e = norme(np.cross(w, T)); a, b = (pix("877", H2S((p + s * r * e)[None]))[0][0] for s in (1, -1)); print(nom, round(t, 1), "centre", pix("877", q[None])[0][0].round(0), "bords", a.round(0), b.round(0), "largeur", round(float(np.linalg.norm(a - b)), 1))
