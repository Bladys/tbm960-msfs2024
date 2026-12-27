# compas : place des reperes le long de l'axe retenu, echelle locale, longueurs pendant le mouvement (contours commun et corrige)
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): exec(open("axe_compas2.py", encoding="utf-8").read())
def place(c, O, Q, axe, v): t = np.linspace(-.1, 1.1, 6000); X = O + t[:, None] * (Q - O); w = c.proj(X)[:, axe]; return float(t[int(np.argmin(np.abs(w - v)))] * np.linalg.norm(Q - O))
def echelle(c, X, u): r = c.rayon(c.proj(X[None])) [0]; n = np.cross(u, r); n /= np.linalg.norm(n); q = c.proj(np.array([X - .5 * n, X + .5 * n])); return float(np.linalg.norm(q[1] - q[0]))
def bilan(Q, V):
    Q, V = np.array(Q, float), np.array(V, float); O = F.applique(P, V); u = (Q - O) / np.linalg.norm(Q - O)
    print("Q %s V %s O %s L ferme %.2f ouvert %.2f" % (np.round(Q, 2), np.round(V, 2), np.round(O, 2), np.linalg.norm(V - Q), np.linalg.norm(O - Q)))
    print("  ecarts LVYd", np.round(dist(A, O, Q, D), 1).tolist(), " LVY1", np.round(dist(B, O, Q, Yc), 1).tolist(), " tete", np.round(A.proj(O)[0], 1), " bas LVY1", np.round(B.proj(Q)[0], 1))
    for nom, c, v in (("tete LVYd", A, 167), ("col LVYd", A, 174), ("col LVY1", B, 12), ("epaule LVY1", B, 22), ("manchon haut LVY1", B, 140), ("manchon haut LVYd", A, 221), ("manchon bas LVY1", B, 184), ("manchon bas LVYd", A, 232), ("fin corps LVY1", B, 266), ("fin corps LVYd", A, 261), ("embout bas haut LVY1", B, 416), ("rotule basse LVY1", B, 428), ("bout LVY1", B, 437)):
        z = place(c, O, Q, 1, v); print("  %-22s z %.2f   echelle %.1f px/in" % (nom, z, echelle(c, O + z * u, u)))
    L = []
    for t in np.linspace(0, 1, 41): M = F.etat(soute=float(t))["PORTE_SOUTE"]; L.append((float(np.linalg.norm(F.applique(M, V) - Q)), round(float(t), 3)))
    print("  longueur min %.2f a t %.3f, max %.2f a t %.3f" % (*min(L), *max(L)))
bilan((24.30, -3.90, K.bord(-4.0) - .70), (23.55, 5.08, K.bord(5.08) - 2.81))
bilan((24.30, -3.90, K.bord(-4.0) - .62), (23.50, 5.05, K.bord(5.05) - 2.90))
# largeurs du corps dans les deux photos, perpendiculairement a l'axe
from PIL import Image
im = {n: np.asarray(Image.open("../../recherche/videos/stills/%s.jpg" % n).convert("RGB")).astype(float).mean(2) for n in ("LVYd", "LVY1")}
def profil(n, Pp, d, w=16, pas=.5):
    d = np.array(d, float) / np.linalg.norm(d); k = np.array([d[1], -d[0]]); s = np.arange(-w, w + .1, pas); out = np.zeros(len(s))
    for e in np.arange(-2, 2.1, .5):
        X = np.array(Pp) + s[:, None] * k + e * d; i = np.floor(X).astype(int); f = X - i; I = im[n]; g = lambda a, b: I[np.clip(i[:, 1] + b, 0, I.shape[0] - 1), np.clip(i[:, 0] + a, 0, I.shape[1] - 1)]
        out += (g(0, 0) * (1 - f[:, 0]) + g(1, 0) * f[:, 0]) * (1 - f[:, 1]) + (g(0, 1) * (1 - f[:, 0]) + g(1, 1) * f[:, 0]) * f[:, 1]
    return s, out / 9
for n, L in (("LVYd", [(870.6, 187), (867.3, 200), (866.0, 205), (854.4, 252), (853.4, 256)]), ("LVY1", [(481.4, 40), (481.3, 55), (479.5, 170), (477.4, 225), (477.3, 240), (477.2, 255), (476.9, 300), (476.0, 350)])):
    for p in L: s, v = profil(n, p, (-2.35, 10) if n == "LVYd" else (-.25, 10), 9 if n == "LVYd" else 16, .5 if n == "LVYd" else 1); print(n, p, " ".join("%d" % t for t in v))
