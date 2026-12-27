"""camera calee sur user_1.png : rend une zone de la photo, avec ou sans certains modules"""
from rendu import *
p1 = np.load(REF + "cam1.npy")
def base(p):
    cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)
def proj(p, X): X = np.atleast_2d(X); a, r, h = base(p); d = X - p[:3]; z = d @ a; return np.c_[p[7] + p[6] * (d @ r) / z, p[8] - p[6] * (d @ h) / z]
def rayon(p, u, v): a, r, h = base(p); d = a + r * (u - p[7]) / p[6] + h * (p[8] - v) / p[6]; return d / np.linalg.norm(d)
def zone(S, p, r, f, nom=None, **k):
    """rend le rectangle r = (x0, y0, x1, y1) de la photo, agrandi f fois"""
    a, d, h = base(p); W2 = max(p[7] - r[0], r[2] - p[7]); H2 = max(p[8] - r[1], r[3] - p[8]); g = H2 / p[6]; LL, HH = int(round(2 * W2 * f)), int(round(2 * H2 * f)); K = camera(p[:3], a, d, g); im, Q, Z = rend(S, K, LL, HH, None, **k); x0, y0 = int(round((r[0] - p[7] + W2) * f)), int(round((r[1] - p[8] + H2) * f)); L, H = int((r[2] - r[0]) * f), int((r[3] - r[1]) * f); im = im.crop((x0, y0, x0 + L, y0 + H)); S.der_I = S.der_I[y0:y0 + H, x0:x0 + L]
    if nom: im.save(nom)
    return im, Q[y0:y0 + H, x0:x0 + L], Z[y0:y0 + H, x0:x0 + L]
def zone(S, p, r, f, nom=None, **k):
    """rend le rectangle r = (x0, y0, x1, y1) de la photo, agrandi f fois : camera tournee vers le centre de la zone (petite deformation sans importance)"""
    a, d, h = base(p); cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2; a2 = rayon(p, cx, cy); dr = rayon(p, cx + 1, cy) - a2; dr -= a2 * (dr @ a2); dr /= np.linalg.norm(dr); L, H = int((r[2] - r[0]) * f), int((r[3] - r[1]) * f); pas = np.linalg.norm(np.cross(rayon(p, cx, cy + 1), a2)); K = camera(p[:3], a2, dr, (r[3] - r[1]) / 2 * pas); im, Q, Z = rend(S, K, L, H, nom, **k); return im, Q, Z
