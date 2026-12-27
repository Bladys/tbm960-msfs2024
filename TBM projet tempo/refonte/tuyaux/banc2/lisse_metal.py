"""Lisse le bord entre la peinture metallisee (metal 191) et les teintes unies (metal 0) dans les images COMP de la livree par defaut.
La couleur passe de l'une a l'autre en quelques pixels, le metal passait d'un seul coup : points clairs et sombres le long des bandes.
La part de chaque teinte est relue dans la couleur, et le metal suit la meme part. Une image deja traitee porte la marque "metal_lisse" : la relancer ne change rien.
usage : lisse_metal.py <projet> [verifie]"""
import sys, os, numpy as np, scipy.ndimage as nd
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, PngImagePlugin
ATLAS = ["AILE", "VOILURE"]; METAL = 191      # le fuselage sort deja lisse de sa propre chaine

def lineaire(a): a = a.astype(np.float32) / 255; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)

def bords(m):
    """pixels situes a la limite entre metallise et uni"""
    s, d = np.abs(m - METAL) <= 3, m <= 10; u = np.ones((3, 3), bool)
    return s, d, nd.binary_dilation(s, u, 2) & nd.binary_dilation(d, u, 2)

def durs(m):
    s, d, _ = bords(m); return int((s[:, 1:] & d[:, :-1] | d[:, 1:] & s[:, :-1]).sum() + (s[1:] & d[:-1] | d[1:] & s[:-1]).sum())

def traite(d, nom, ecrit=True):
    q = os.path.join(d, "TBM960_%s_COMP.png" % nom); im = Image.open(q); im.load(); c = np.array(im.convert("RGB")); m = c[..., 2].astype(np.int16); avant = durs(m)
    if im.info.get("metal_lisse") or not ecrit: return nom, avant, avant, 0
    a = np.asarray(Image.open(os.path.join(d, "TBM960_%s_ALBD.png" % nom)).convert("RGB")); f = a.shape[0] // m.shape[0]; a = lineaire(a)
    if f > 1: h = m.shape[0]; a = a.reshape(h, f, h, f, 3).mean((1, 3))
    s, u, b = bords(m); e = np.ones((3, 3), bool); G = lambda x: nd.gaussian_filter(x.astype(np.float32), 2.5, truncate=2.4)
    def cote(k):
        k = nd.binary_erosion(k, e, 2); w = G(k); return w, np.stack([G(np.where(k, a[..., i], 0)) for i in range(3)], -1) / np.maximum(w, 1e-6)[..., None]
    ws, cs = cote(s); wu, cu = cote(u); v = cu - cs; n = (v * v).sum(-1); part = np.clip(((a - cs) * v).sum(-1) / np.maximum(n, 1e-6), 0, 1); sur = b & (ws > .01) & (wu > .01) & (n > .002)
    flou = nd.gaussian_filter(m.astype(np.float32), .8); r = np.where(sur, METAL * (1 - part), np.where(b & (s | u), flou, m)); c[..., 2] = np.clip(np.round(r), 0, 255).astype(np.uint8)
    t = PngImagePlugin.PngInfo(); t.add_text("metal_lisse", "1"); Image.fromarray(c).save(q + ".neuf", "PNG", pnginfo=t, compress_level=4); os.replace(q + ".neuf", q)
    return nom, avant, durs(c[..., 2].astype(np.int16)), float((sur & b).sum()) / max(1, b.sum())

if __name__ == "__main__":
    P = sys.argv[1]; D = os.path.join(P, "texture"); V = len(sys.argv) > 2 and sys.argv[2] == "verifie"; L = [n for n in ATLAS if os.path.exists(os.path.join(D, "TBM960_%s_COMP.png" % n))]; mal = 0
    with ProcessPoolExecutor(4) as X:
        for n, a, b, p in X.map(traite, [D] * len(L), L, [not V] * len(L)):
            print("%-13s passages brusques %7d -> %6d   suivis d'apres la couleur %.0f %%" % (n, a, b, 100 * p))
    if V: mal = sum(not Image.open(os.path.join(D, "TBM960_%s_COMP.png" % n)).info.get("metal_lisse") for n in L); print("ECHEC : %d images non traitees" % mal if mal else "OK   metal lisse dans les %d planches" % len(L)); sys.exit(mal > 0)
