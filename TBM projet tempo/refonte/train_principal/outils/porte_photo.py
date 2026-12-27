# contour de la porte de jambe (et de la porte basse) projete sur la photo officielle b avec la camera calee : mesure du haut de la porte
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path[:0] = [sys.argv[1], sys.argv[2]]                 # atelier/aile, atelier/commun
import cotes_aile as G
IN = .0254; Z = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/train_principal/"; c = np.load(Z + "travail/camera_b.npz"); o, R, f, s = c["pos"], c["R"], float(c["f"]), float(c["s"])
def proj(P): Q = (np.atleast_2d(P) * IN - o) @ R.T; return np.c_[750 + f * Q[:, 0] / Q[:, 2], 500.5 - f * Q[:, 1] / Q[:, 2]]
def rayon(u, v): d = np.array([(u - 750) / f, -(v - 500.5) / f, 1.0]) @ R; return o / IN, d
def dense(C, pas=.25):
    C = np.asarray(C, float); out = []
    for a, b in zip(C, np.roll(C, -1, 0)): n = max(1, int(np.linalg.norm(b - a) / pas)); out += [a + (b - a) * k / n for k in range(n)]
    return np.array(out)
J = G.de_ferme("porte_jambe"); D = dense(G.PORTE_JAMBE); E = G.applique(J, G.peau(D[:, 0], D[:, 1], "b", 0)); I = G.applique(J, G.peau(D[:, 0], D[:, 1], "b", -.62)); p, q = proj(E), proj(I)
im = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/daher_trappe_basse_b.jpg").convert("RGB"); x0, y0, x1, y1 = 1000, 60, 1260, 840; k = 3
im = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS); d = ImageDraw.Draw(im)
for w, col in ((p, (255, 0, 0)), (q, (0, 160, 255))):
    w = (w - (x0, y0)) * k; d.line([tuple(v) for v in w] + [tuple(w[0])], fill=col, width=1)
    for i in range(0, len(w), 8): d.ellipse([w[i, 0] - 2, w[i, 1] - 2, w[i, 0] + 2, w[i, 1] + 2], outline=col)
im.save(Z + "travail/zoom/porte_photo.png"); print(im.size)
# pour des points releves sur la photo (bord exterieur du bourrelet), le point du plan moyen de la porte : (x, a) ferme
JI = np.linalg.inv(J); n0 = np.array([0, 1.0, 0])
def ferme(u, v):
    A, d_ = rayon(u, v); A = G.applique(JI, A.reshape(1, 3))[0]; d_ = JI[:3, :3] @ d_; t = 0.0; y = -30.0
    for _ in range(30):
        t = (y - A[1]) / d_[1]; P = A + t * d_; y = float(G.peau(np.array([P[0]]), np.array([P[2]]), "b", 0)[0, 1])
    return P[0], P[2]
for a in sys.argv[3:]:
    u, v = (float(t) for t in a.split(",")); X = ferme(u, v); m = np.linalg.norm(D - np.array(X), axis=1); i = int(m.argmin()); print("photo (%6.1f, %6.1f) -> porte fermee x %.2f a %.2f ; contour du modele le plus proche x %.2f a %.2f, ecart %.2f in" % (u, v, *X, *D[i], m[i]))
