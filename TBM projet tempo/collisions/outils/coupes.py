# -*- coding: utf-8 -*-
"""Coupes a a constant (ou x constant) de plusieurs modeles, dessinees en planche. Pouces, repere H.
coupes.py sortie.png axe valeurs... [-m MODELE[:LOD][:ANIM=t,...]] ..."""
import sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/allege")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from gltf_np import Modele
D = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model"


def triangles(spec):
    p = spec.split(":"); nom = p[0]; niv = int(p[1]) if len(p) > 1 and p[1] else 0; temps = {q.split("=")[0]: float(q.split("=")[1]) for q in p[2].split(",")} if len(p) > 2 and p[2] else None
    m = Modele(f"{D}/{nom}_LOD{niv}.gltf"); T, N, noms = [], [], []
    for n, cle, ma, X, I in m.morceaux(temps):
        if "ASOBO_material_invisible" in ma.get("extensions", {}): continue
        T.append(X[I] / .0254); N.append(np.full(len(I), len(noms))); noms.append((n, ma.get("name", "")))
    return np.concatenate(T), np.concatenate(N), noms


def coupe(T, axe, v):
    d = T[:, :, axe] - v; s = (d > 0); c = s.sum(1); k = np.where((c == 1) | (c == 2))[0]; t, e = T[k], d[k]; so = s[k]; seul = np.where(so.sum(1) == 1, so.argmax(1), (~so).argmax(1)); r = np.arange(len(k)); a, b = (seul + 1) % 3, (seul + 2) % 3
    P0, P1, P2 = t[r, seul], t[r, a], t[r, b]; d0, d1, d2 = e[r, seul], e[r, a], e[r, b]
    A = P0 + (P1 - P0) * (d0 / (d0 - d1))[:, None]; B = P0 + (P2 - P0) * (d0 / (d0 - d2))[:, None]; return A, B, k


if __name__ == "__main__":
    out, axe = sys.argv[1], "xya".index(sys.argv[2]); i = sys.argv.index("-m"); V = [float(x) for x in sys.argv[3:i]]; M = [x for x in sys.argv[i + 1:] if x != "-m"]
    S = [triangles(s)[0] for s in M]; u, v = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[axe]
    al = np.concatenate([np.concatenate([np.concatenate(coupe(T, axe, w)[:2]) for w in V]) for T in S]); lo, hi = al[:, [u, v]].min(0) - 2, al[:, [u, v]].max(0) + 2
    e = min(12, 560 / max((hi - lo)[0], 1), 420 / max((hi - lo)[1], 1)); W, H = int((hi - lo)[0] * e) + 1, int((hi - lo)[1] * e) + 1; nc = max(1, min(len(V), 1900 // W)); nl = -(-len(V) // nc); im = Image.new("RGB", (nc * W, nl * H), "white"); dr = ImageDraw.Draw(im); C = ["#000", "#c00", "#06c", "#080", "#a0a", "#a60"]
    for q, w in enumerate(V):
        ox, oy = (q % nc) * W, (q // nc) * H; px = lambda P: np.c_[ox + (P[:, u] - lo[0]) * e, oy + H - 1 - (P[:, v] - lo[1]) * e]
        pas = 10
        for g in np.arange(np.ceil(lo[0] / pas) * pas, hi[0], pas): dr.line([ox + (g - lo[0]) * e, oy, ox + (g - lo[0]) * e, oy + H], fill="#e4e4e4" if g else "#aaa"); dr.text((ox + (g - lo[0]) * e + 1, oy + H - 11), "%g" % g, fill="#999")
        for g in np.arange(np.ceil(lo[1] / pas) * pas, hi[1], pas): dr.line([ox, oy + H - 1 - (g - lo[1]) * e, ox + W, oy + H - 1 - (g - lo[1]) * e], fill="#e4e4e4" if g else "#aaa"); dr.text((ox + 1, oy + H - 1 - (g - lo[1]) * e), "%g" % g, fill="#999")
        for s, T in enumerate(S):
            A, B, k = coupe(T, axe, w); A, B = px(A), px(B)
            for a, b in zip(A, B): dr.line([*a, *b], fill=C[s % 6])
        dr.text((ox + 4, oy + 3), "%s = %g" % ("xya"[axe], w), fill="#000"); dr.rectangle([ox, oy, ox + W - 1, oy + H - 1], outline="#888")
    im.save(out); print(out, im.size, "echelle", round(e, 2))
