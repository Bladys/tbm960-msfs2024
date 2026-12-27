"""Mesures sur les photos calees : projection, rayon -> peau, redressement d'un morceau de peau."""
import os, sys, json, numpy as np
R0 = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path.insert(0, R0 + "src")
import surface_fuselage as S
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
PH = json.load(open(R0 + "src/photos_fus.json", encoding="utf-8")); CAM = PH["cameras"]; VUE = PH["vues"]; _I = {}
FIC = {k: R0 + "pointage/photos/" + k + ".jpg" for k in CAM}
for _k, _p in (("kj", "travail/equipements/red/kj_droit.jpg"), ("nx", "recherche/empennage/photos/aero25_832_960.jpg"), ("hf22", "pointage/photos/fhahf22.jpg"), ("n4md", "pointage/photos/n4md.jpg"), ("fbnv", "recherche/antennes/img/z_dfbnv1.jpg"), ("nxg", "recherche/empennage/photos/aero25_833_960.jpg"), ("a960", "recherche/structure/img/aopa_960_01.jpg"), ("a980", "recherche/structure/img/aopa_980_3.jpg")):
    _f = R0 + "travail/equipements/cam_%s.json" % _k
    if os.path.exists(_f): CAM[_k] = json.load(open(_f)); FIC[_k] = R0 + _p
def image(ph):
    if ph not in _I: _I[ph] = np.asarray(Image.open(FIC[ph]).convert("RGB")).astype(np.float32)
    return _I[ph]
def cam(ph, P, disto=True):
    """points H -> pixels de la photo d'origine (disto) ou du plan redresse, et profondeur."""
    c = CAM[ph]; X = (np.asarray(P, float) - np.array(c["pos"])) @ np.array(c["R"]).T; ux, uy = X[..., 0] / X[..., 2], X[..., 1] / X[..., 2]; k = 1 + c["k1"] * (ux ** 2 + uy ** 2) if disto else 1.0
    return np.stack([c["w"] / 2 + c["f"] * ux * k, c["h"] / 2 + c["f"] * uy * k], -1), X[..., 2]
def proj(v, P):
    """points H -> pixels de vues_fus/<v>.jpg (1200 de large)."""
    q = VUE[v]; uv, z = cam(q["photo"], P, False); return (uv - np.array([q["x0"], q["y0"]])) * 1200 / q["w"]
_G = None
def grille():
    global _G
    f = R0 + "travail/equipements/peau_grille.npz"
    if _G is None:
        if not os.path.exists(f):
            th = np.radians(np.arange(-180, 180.01, .5)); a = np.arange(-363.6, -73.0, .5); T, A = np.meshgrid(th, a, indexing="ij"); np.savez(f, th=th, a=a, P=S.point(T, A), N=S.normale(T, A))
        z = np.load(f); _G = (z["th"], z["a"], z["P"], z["N"])
    return _G
def rayon(ph, uv, disto=True):
    """rayon (origine, direction) d'un pixel de la photo d'origine."""
    c = CAM[ph]; d = np.array([(uv[0] - c["w"] / 2) / c["f"], (uv[1] - c["h"] / 2) / c["f"]]); u = d.copy()
    if disto:
        for _ in range(8): u = d / (1 + c["k1"] * (u @ u))
    D = np.array(c["R"]).T @ np.array([u[0], u[1], 1.0]); return np.array(c["pos"]), D / np.linalg.norm(D)
def sur_peau(O, D, d=0.0):
    """premier point de la peau (decalee de d) touche par le rayon."""
    th, a, P, N = grille(); Q = P + d * N if d else P; V = Q - O; t = V @ D; e = np.linalg.norm(V - t[..., None] * D, axis=-1); face = (N * (O - Q)).sum(-1) > 0; e = np.where(face, e, 1e9); m = e < 1.2
    if not m.any(): return None
    k = np.argmin(np.where(m, t + 3 * e, 1e9)); i, j = np.unravel_index(k, e.shape); p, q = th[i], a[j]
    for _ in range(12):      # Newton sur (theta, a)
        X = S.point(p, q, d); h = 1e-3; U = (S.point(p + h, q, d) - X) / h; W = (S.point(p, q + .05, d) - X) / .05; M = np.stack([U, W, -D], 1); s = np.linalg.solve(M, O - X); p += np.clip(s[0], -.05, .05); q += np.clip(s[1], -3, 3)
    return S.point(p, q, d)
def inv(v, x, y, d=0.0):
    """pixel (x, y) de vues_fus/<v>.jpg -> point de la peau."""
    q = VUE[v]; O, D = rayon(q["photo"], (q["x0"] + x * q["w"] / 1200, q["y0"] + y * q["w"] / 1200), False); return sur_peau(O, D, d)
def plan(v, x, y, axe, val):
    """pixel -> point du plan x|y|a = val."""
    q = VUE[v]; O, D = rayon(q["photo"], (q["x0"] + x * q["w"] / 1200, q["y0"] + y * q["w"] / 1200), False); i = "xya".index(axe); return O + D * (val - O[i]) / D[i]
def _prend(im, uv):
    H, W = im.shape[:2]; x, y = uv[..., 0] - .5, uv[..., 1] - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - i)[..., None], (y - j)[..., None]; ok = (i >= 0) & (j >= 0) & (i < W - 1) & (j < H - 1); i, j = np.clip(i, 0, W - 2), np.clip(j, 0, H - 2)
    v = im[j, i] * (1 - fx) * (1 - fy) + im[j, i + 1] * fx * (1 - fy) + im[j + 1, i] * (1 - fx) * fy + im[j + 1, i + 1] * fx * fy; return np.where(ok[..., None], v, 40)
def redresse(ph, a0, a1, y0, y1, cote, nom, ech=60, d=0.0, surf="flanc", contraste=True, pas=1.0):
    """peau vue de face : horizontale a (nez a gauche si cote = 1, a droite si -1), verticale y (surf = flanc) ou x (surf = toit | ventre). ech = pixels par pouce."""
    a0, a1 = min(a0, a1), max(a0, a1); W, H = int((a1 - a0) * ech), int((y1 - y0) * ech); s = (np.arange(W) + .5) / ech; av = (a1 - s) if cote > 0 else (a0 + s); yv = y1 - (np.arange(H) + .5) / ech
    na, ny = max(8, int((a1 - a0) * 4)), max(8, int((y1 - y0) * 4)); ga, gy = np.linspace(av[0], av[-1], na), np.linspace(yv[0], yv[-1], ny); A, Y = np.meshgrid(ga, gy)
    G = S.flanc(Y, A, cote, d) if surf == "flanc" else (S.toit(Y, A, d) if surf == "toit" else S.ventre(Y, A, d)); uv, _ = cam(ph, G)
    fx = np.linspace(0, na - 1.001, W); fy = np.linspace(0, ny - 1.001, H); ix, iy = fx.astype(int), fy.astype(int); tx, ty = (fx - ix)[None, :, None], (fy - iy)[:, None, None]
    q = uv[iy][:, ix] * (1 - tx) * (1 - ty) + uv[iy][:, ix + 1] * tx * (1 - ty) + uv[iy + 1][:, ix] * (1 - tx) * ty + uv[iy + 1][:, ix + 1] * tx * ty
    im = _prend(image(ph), q)
    if contraste: lo, hi = np.percentile(im, 1), np.percentile(im, 99); im = (im - lo) / max(hi - lo, 1) * 255
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
    for k in np.arange(np.ceil(a0 / pas) * pas, a1, pas): x = (a1 - k) * ech if cote > 0 else (k - a0) * ech; dr.line((x, 0, x, H), fill=(255, 255, 0) if abs(k / (5 * pas) - round(k / (5 * pas))) < 1e-6 else (120, 120, 0)); dr.text((x + 2, 1), "%g" % k, font=f, fill=(255, 255, 0))
    for k in np.arange(np.ceil(y0 / pas) * pas, y1, pas): y = (y1 - k) * ech; dr.line((0, y, W, y), fill=(0, 255, 255) if abs(k / (5 * pas) - round(k / (5 * pas))) < 1e-6 else (0, 110, 110)); dr.text((2, y + 1), "%g" % k, font=f, fill=(0, 255, 255))
    im.save(nom, quality=92); uvc, _ = cam(ph, G[ny // 2, na // 2]); u2, _ = cam(ph, G[ny // 2, na // 2 - 1]); print(nom, im.size, "pixels photo par pouce ~ %.1f" % (np.linalg.norm(uvc - u2) / abs(ga[1] - ga[0])))
if __name__ == "__main__":
    for v, P in (("kt_hublots", (26.1, 1.0, -194.6)), ("kt_cabine", (26.1, 1.0, -194.6)), ("kt_av", (25.64, 3.57, -74.92)), ("pg_av", (-25.61, 3.63, -74.34)), ("pg_arriere", (-14.81, 7.39, -312.1)), ("oe_toit", (0, 36.7, -149.7))): print(v, P, proj(v, np.array(P, float)).round(1))
    for v, x, y in (("kt_hublots", 803, 610), ("kt_av", 322, 413), ("pg_arriere", 408, 478)): print(v, x, y, inv(v, x, y).round(2))
def redresse_plan(ph, x, a0, a1, y0, y1, nom, ech=40, nez="droite", pas=1.0, axe="x", titre=""):
    """plan x = cste (axe "x") vu de cote : horizontale a, verticale y."""
    a0, a1 = min(a0, a1), max(a0, a1); W, H = int((a1 - a0) * ech), int((y1 - y0) * ech); s = (np.arange(W) + .5) / ech; av = a0 + s if nez == "droite" else a1 - s; yv = y1 - (np.arange(H) + .5) / ech; A, Y = np.meshgrid(av, yv); P = np.stack([np.full(A.shape, float(x)), Y, A], -1); q, _ = cam(ph, P); im = _prend(image(ph), q)
    lo, hi = np.percentile(im, 1), np.percentile(im, 99); im = Image.fromarray(np.clip((im - lo) / max(hi - lo, 1) * 255, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13); X = (lambda k: (k - a0) * ech) if nez == "droite" else (lambda k: (a1 - k) * ech)
    for k in np.arange(np.ceil(a0 / pas) * pas, a1, pas): g = abs(k / (5 * pas) - round(k / (5 * pas))) < 1e-6; dr.line((X(k), 0, X(k), H), fill=(230, 220, 0) if g else (110, 110, 0)); dr.text((X(k) + 2, 1), "%g" % k, font=f, fill=(255, 255, 0))
    for k in np.arange(np.ceil(y0 / pas) * pas, y1, pas): yy = (y1 - k) * ech; g = abs(k / (5 * pas) - round(k / (5 * pas))) < 1e-6; dr.line((0, yy, W, yy), fill=(0, 230, 230) if g else (0, 100, 100)); dr.text((2, yy + 1), "%g" % k, font=f, fill=(0, 255, 255))
    ag = np.linspace(a0, a1, 200); t = S.toit(np.full(200, float(x)), ag) if y0 > 10 else S.ventre(np.full(200, float(x)), ag); dr.line([(X(p[2]), (y1 - p[1]) * ech) for p in t], fill=(255, 0, 0), width=1); dr.text((40, H - 18), titre or ph, font=f, fill=(255, 90, 90)); im.save(nom, quality=92); print(nom, im.size)
