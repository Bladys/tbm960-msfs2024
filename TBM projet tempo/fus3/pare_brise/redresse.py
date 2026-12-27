"""Bandes redressees le long de la couture, et vues redressees du flanc : pour lire les vis et les joints sur plusieurs photos dans la meme echelle.
python redresse.py bande <src> <sortie.jpg>          -> une bande par photo, abscisse s (pouces, 0 = axe, + = gauche), ecart e
python redresse.py zone <src> <sortie.jpg> cote u0,u1,a0,a1 photo,photo   (carte K0) echelle"""
import sys, os, json, numpy as np
from unittest.mock import MagicMock
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
mode, src, sortie = sys.argv[1:4]
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.dont_write_bytecode = True; sys.path[:0] = [src]
import surface_fuselage as S, cotes_fuselage as F, tolerie as T
import pieces_fus_vitrage as V
sys.path[:0] = [W + "fuselage/pointage"]
ici = os.getcwd(); os.chdir(W + "fuselage/pointage")
from calque import proj as proj_, CAM
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates
CV = json.load(open(W + "fuselage/travail/vitrage/photos_vitrage.json", encoding="utf-8"))["cameras"]
FICH = dict(a960=W + "fuselage/recherche/structure/img/aopa_960_01.jpg", a980=W + "fuselage/recherche/structure/img/aopa_980_3.jpg")
_I = {}
def photo(n):
    if n not in _I: _I[n] = np.asarray(Image.open(FICH.get(n, W + "fuselage/pointage/photos/%s.jpg" % n)).convert("RGB"), np.float32)
    return _I[n]
def oeil(n):
    if n in FICH: return np.array(CV[n]["pos"], float)
    return CAM[n][4:7]
def proj(n, X):
    if n not in FICH: return proj_(n, X)
    c = CV[n]; Y = (np.asarray(X, float) - np.array(c["pos"])) @ np.array(c["R"]).T; return np.stack([c["w"] / 2 + c["f"] * Y[:, 0] / Y[:, 2], c["h"] / 2 + c["f"] * Y[:, 1] / Y[:, 2]], 1)
def tire(n, X, N=None):
    P = proj(n, X); I = photo(n); o = np.stack([map_coordinates(I[..., k], [P[:, 1] - .5, P[:, 0] - .5], order=1, mode="constant", cval=128) for k in range(3)], 1)
    if N is not None: v = oeil(n) - X; v /= np.linalg.norm(v, axis=1, keepdims=True); o[(v * N).sum(1) < .06] = 60
    return o
def etire(A):
    B = A.copy(); g = B[(np.abs(B - 60).max(2) > 0)]; lo, hi = np.percentile(g, 1), np.percentile(g, 99); return np.clip((B - lo) / max(hi - lo, 1) * 255, 0, 255)
fo = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15); K0 = V.K0
if mode == "bande":
    CC, _ = V.couture(); l = V.pouces(K0, CC); s0 = l - l[-1] / 2; R1 = T.decale(CC, 1.0, False); sg = 1 if (R1[len(R1) // 2] - CC[len(CC) // 2])[1] < 0 else -1; W_ = T._dehors(CC, False) * sg
    s = np.arange(-33, 33.001, .035); e = np.arange(-.8, 2.6, .035); C = np.stack([np.interp(s, s0, CC[:, i]) for i in (0, 1)], 1); w = np.stack([np.interp(s, s0, W_[:, i]) for i in (0, 1)], 1); Q = (C[None] + e[:, None, None] * w[None]).reshape(-1, 2); X, N = K0.point(Q), K0.normale(Q); x = X[:, 0]
    sens = -1 if x[:len(s)][-1] < 0 else 1; L = []
    for n in ("n330kt", "fhahf554", "n960dh", "fhahf651", "n961pg", "a980", "a960", "oeemh"):
        A = etire(tire(n, X, N).reshape(len(e), len(s), 3)); im = Image.fromarray(A.astype(np.uint8)); d = ImageDraw.Draw(im); g = lambda v: (v - s[0]) / .035; y0 = (0 + .8) / .035
        for q in range(-32, 33, 2): d.line([(g(q), 0), (g(q), 5 if q % 10 else 12)], fill=(255, 0, 0))
        for q in V.VIS_COUTURE if not hasattr(V, "S_COUTURE") else V.S_COUTURE:
            for c in (-1, 1): d.line([(g(c * q), im.height - 9), (g(c * q), im.height)], fill=(255, 0, 255), width=2)
        d.line([(0, y0), (6, y0)], fill=(0, 255, 0)); d.line([(im.width - 6, y0), (im.width, y0)], fill=(0, 255, 0)); d.line([(0, y0 + .5 / .035), (6, y0 + .5 / .035)], fill=(0, 255, 255)); d.text((4, 14), n + "  s>0 = " + ("gauche" if sens > 0 else "droite"), fill=(255, 255, 0), font=fo); L.append(im)
    z = Image.new("RGB", (L[0].width, sum(i.height + 4 for i in L))); y = 0
    for i in L: z.paste(i, (0, y)); y += i.height + 4
    z.save(sortie, quality=92); print(sortie, z.size)
elif mode == "bord":                              # python redresse.py bord <src> <sortie.jpg> <ouverture gauche> photo,photo e0,e1 [ouverture droite pour les photos de droite]
    nom = sys.argv[4]; ph = sys.argv[5].split(","); e0, e1 = map(float, sys.argv[6].split(",")); L = []; pas = .035 if len(sys.argv) < 8 else float(sys.argv[7])
    for n in ph:
        dr = n in ("n961pg", "a980") and nom.startswith("pare_brise"); no = nom.replace("_g", "_d") if dr else nom
        k, C = F.contour(no); C = T.serre(C, .1, .1); P = k.point(C); i = int(np.lexsort((np.abs(P[:, 0]), ))[0]) if nom.startswith("pare_brise") else 0
        if nom.startswith("pare_brise"): i = int((P[:, 2] - 2 * np.abs(P[:, 0])).argmax())
        C = np.roll(C, -i, 0); P = np.roll(P, -i, 0)
        if nom.startswith("pare_brise") and P[len(P) // 8, 1] > P[0, 1] + .6 and abs(P[len(P) // 8, 0]) < 5: C = np.r_[C[:1], C[1:][::-1]]; P = k.point(C)      # part du coin bas interieur, le long du bas
        W_ = T._dehors(T.direct(C)); W_ = W_ if T.aire(C) > 0 else W_[::-1]; D = np.r_[C, C[:1]]; Pf = k.point(D); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pf, axis=0), axis=1))]; s = np.arange(0, l[-1], pas); e = np.arange(e1, e0, -pas); WW = np.r_[W_, W_[:1]]
        c0 = np.stack([np.interp(s, l, D[:, i]) for i in (0, 1)], 1); w0 = np.stack([np.interp(s, l, WW[:, i]) for i in (0, 1)], 1); Q = (c0[None] + e[:, None, None] * w0[None]).reshape(-1, 2); X, N = k.point(Q), k.normale(Q); A = etire(tire(n, X, N).reshape(len(e), len(s), 3)); im = Image.fromarray(A.astype(np.uint8)); d = ImageDraw.Draw(im); y0 = e1 / pas
        for q in range(0, int(l[-1]), 2): d.line([(q / pas, im.height - 5 if q % 10 else im.height - 12), (q / pas, im.height)], fill=(255, 0, 0))
        for q in range(0, int(l[-1]), 10): d.text((q / pas + 3, im.height - 18), str(q), fill=(255, 80, 0), font=fo)
        for q in (0, .5, 1.0): d.line([(0, y0 - q / pas), (7, y0 - q / pas)], fill=(0, 255, 0) if q == 0 else (0, 255, 255))
        for sx in (20, 40, 60, 80): d.point([(sx / pas, y0)], fill=(0, 255, 0))
        d.text((10, 2), n, fill=(255, 255, 0), font=fo); L.append(im); np.set_printoptions(linewidth=250, suppress=True); print(n, "tour %.1f" % l[-1], "points tous les 5 po :", [tuple(np.round([np.interp(q, l, Pf[:, j]) for j in range(3)], 1).tolist()) for q in range(0, int(l[-1]), 5)] if n == ph[0] else "")
    z = Image.new("RGB", (max(i.width for i in L), sum(i.height + 4 for i in L))); y = 0
    for i in L: z.paste(i, (0, y)); y += i.height + 4
    z.save(sortie, quality=92); print(sortie, z.size)
else:
    c = float(sys.argv[4]); u0, u1, a0, a1 = map(float, sys.argv[5].split(",")); ph = sys.argv[6].split(","); k = float(sys.argv[7]) if len(sys.argv) > 7 else 30; npz = sys.argv[8] if len(sys.argv) > 8 else None
    u = np.arange(u0, u1, 1 / k); a = np.arange(a1, a0, -1 / k); U, A_ = np.meshgrid(u, a); Q = np.stack([U.ravel() * 1.0, A_.ravel()], 1); X, N = K0.point(Q), K0.normale(Q); L = []
    D = np.load(npz) if npz else None
    for n in ph:
        A = etire(tire(n, X, N).reshape(len(a), len(u), 3)); im = Image.fromarray(A.astype(np.uint8)); d = ImageDraw.Draw(im); d.text((4, 4), n, fill=(255, 255, 0), font=fo)
        for q in range(math_ := int(np.ceil(a0)), int(a1) + 1):
            y = (a1 - q) * k; d.line([(0, y), (8 if q % 5 else 18, y)], fill=(255, 0, 0));
            if q % 5 == 0: d.text((20, y - 8), str(q), fill=(255, 0, 0), font=fo)
        for q in range(int(np.ceil(u0)), int(u1) + 1): d.line([((q - u0) * k, im.height), ((q - u0) * k, im.height - (8 if q % 5 else 18))], fill=(255, 0, 0))
        if D is not None:
            for m in D.files:
                q = D[m]; q = q[(np.sign(q[:, 0]) == np.sign(-(u0 + u1))) | (np.abs(q[:, 0]) < 8)]
                if len(q) < 2: continue
                p = K0.de_points(q); p = np.stack([(p[:, 0] - u0) * k, (a1 - p[:, 1]) * k], 1); co = dict(c=(255, 255, 0), j=(0, 255, 255), v=(255, 0, 255), couture=(80, 255, 80))[m.split("_")[0]]
                if m[0] == "v": [d.ellipse([x - 5, y - 5, x + 5, y + 5], outline=co) for x, y in p]
                else: [d.line([tuple(i), tuple(j)], fill=co) for i, j in zip(p[:-1], p[1:]) if np.linalg.norm(i - j) < k * 1.5]
        L.append(im)
    z = Image.new("RGB", (sum(i.width + 4 for i in L), L[0].height)); x = 0
    for i in L: z.paste(i, (x, 0)); x += i.width + 4
    z.save(sortie, quality=92); print(sortie, z.size)
