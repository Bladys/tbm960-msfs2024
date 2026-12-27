# rendu logiciel de l'ensemble avec une camera quelconque (reprend cale.py de l'auteur de la jambe) : image, profondeur, objet par pixel
import ch, numpy as np, sys
sys.path[:0] = [ch.W + "travail/aile/jambe"]
import cale as CL, mouvement as K
from PIL import Image, ImageDraw
def charge(f): CL.charge(f); return CL.Z
def pose(etat, sans=()):
    Z = CL.Z; e = {**K.CLES, **etat}; M = K.etat(**e); T, N = Z["T"].copy(), Z["N"].copy()
    for i, g in enumerate(Z["groupes"]):
        k = Z["G"] == i; g = str(g)
        if not k.any(): continue
        if g in K.CHAINES: T[k] = K.deforme(g, e[K.CHAINES[g]["cle"]], T[k].reshape(-1, 3), M).reshape(-1, 3, 3); continue
        m = M[g]; T[k] = T[k] @ m[:3, :3].T + m[:3, 3]; N[k] = N[k] @ m[:3, :3].T
    q = np.array([not any(str(n).startswith(s) for s in sans) for n in Z["noms"]])[Z["O"]]; return T[q], N[q], Z["M"][q], Z["O"][q], M
def camb(f=None):
    sys.path.insert(0, ch.W + "travail/aile/puits/ref"); import camb as B
    return dict(C=B.C, M=B.M, f=B.f, pp=(750.0, 500.5))
def proj(c, X): q = (np.asarray(X, float) - c["C"]) @ c["M"].T; return np.stack([c["pp"][0] + c["f"] * q[..., 0] / q[..., 2], c["pp"][1] - c["f"] * q[..., 1] / q[..., 2]], -1), q[..., 2]
def rayon(c, uv): d = np.linalg.solve(c["M"], np.array([(uv[0] - c["pp"][0]) / c["f"], (c["pp"][1] - uv[1]) / c["f"], 1.0])); return c["C"], d
def image(c, etat, boite, zoom, sans=()):
    x0, y0, x1, y1 = boite; T, N, M, O, _ = pose(etat, sans); px, z = proj(c, T); px = (px - np.array([x0, y0])) * zoom; W, H = int((x1 - x0) * zoom), int((y1 - y0) * zoom); l = np.linalg.solve(c["M"], np.array([-.35, .75, -.6])); l /= np.linalg.norm(l); ok = (z > 5).all(1)
    img, prof, ident, nor = CL.raster(px[ok], z[ok], N[ok], M[ok], O[ok], W, H, l); img = np.where((ident >= 0)[..., None], img, .55); return img, prof, ident, nor
def regle(q, boite, k):
    x0, y0, x1, y1 = boite; d = ImageDraw.Draw(q)
    for x in range((int(x0) // 10 + 1) * 10, int(x1), 10):
        d.line([((x - x0) * k, 0), ((x - x0) * k, 6 if x % 50 else 16)], fill=(255, 0, 0))
        if x % 50 == 0: d.text(((x - x0) * k + 2, 2), str(x), fill=(255, 0, 0))
    for y in range((int(y0) // 10 + 1) * 10, int(y1), 10):
        d.line([(0, (y - y0) * k), (6 if y % 50 else 16, (y - y0) * k)], fill=(255, 0, 0))
        if y % 50 == 0: d.text((2, (y - y0) * k + 2), str(y), fill=(255, 0, 0))
    return q
def png(img): return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
