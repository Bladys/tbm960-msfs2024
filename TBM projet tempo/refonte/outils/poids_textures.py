# -*- coding: utf-8 -*-
"""Memoire de la carte graphique prise par les images d'un projet ou d'un module MSFS 2024, une fois compilees.
python poids_textures.py <dossier> [<dossier> ...] [livree=RAYSTUDIO_N530VX] [detail=1] [limite=1070]
Compte les dossiers « texture » trouves, plus une seule livree (texture.<livree>) : une image de livree REMPLACE celle de meme nom de la base.
Regle (mesuree sur nos fichiers compiles, T/refonte/budget/CAHIER.md) : 1 octet par pixel pour une couleur ou un COMP en haute qualite, une image a transparence ou une normale ; 0,5 sinon ; un tiers de plus pour les reductions."""
import glob, os, re, struct, sys

A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); LIV = O.get("livree", "").upper()


def entete(f):
    with open(f, "rb") as h: d = h.read(33)
    assert d[:8] == b"\x89PNG\r\n\x1a\n", f
    l, c = struct.unpack(">II", d[16:24]); return l, c, d[25] in (4, 6)


def fiche(f):
    x = f + ".xml"; t = open(x, encoding="utf-8", errors="replace").read() if os.path.exists(x) else ""
    return (re.findall(r"MTL_BITMAP_\w+", t) or ["?"])[0], "QUALITYHIGH" in t.upper(), "FORCENOALPHA>TRUE" in t.upper().replace(" ", "")


def poids(f):
    l, c, al = entete(f); g, hq, sans = fiche(f); n = os.path.basename(f).upper(); norme = "NORMAL" in g or "_NORM" in n; o = 1.0 if norme or hq or (al and not sans and "_COMP" not in n) else .5
    return l * c * o * 4 / 3 / 2 ** 20, "%dx%d%s%s" % (l, c, " HQ" if hq else "", " alpha" if al and not norme else ""), g


IM = {}
for r in A:
    for d, _, F in os.walk(r):
        b = os.path.basename(d).upper(); k = 0 if b == "TEXTURE" else 1 if LIV and b == "TEXTURE." + LIV else None
        if k is None: continue
        for f in F:
            if f.lower().endswith(".png"): IM.setdefault(f.upper(), {})[k] = os.path.join(d, f)
L = sorted(((*poids(q[max(q)]), n, max(q)) for n, q in IM.items()), reverse=True); T = {}
for m, t, g, n, k in L:
    p = re.sub(r"_(ALBD|COMP|NORM|EMIS|OPACITY)\.PNG$", "", n); T.setdefault(p, []).append((m, t, n.rsplit("_", 1)[-1][:-4], k))
if O.get("detail") == "1":
    for p, q in sorted(T.items(), key=lambda x: -sum(y[0] for y in x[1])): print("%7.1f Mo  %-34s %s" % (sum(y[0] for y in q), p, " ; ".join("%s %s%s" % (y[2], y[1], " (livree)" if y[3] else "") for y in q)))
s = sum(x[0] for x in L); print("%d images, %d jeux, %.1f Mo%s" % (len(L), len(T), s, " avec la livree " + LIV if LIV else "")); lim = float(O.get("limite", 0))
if lim and s > lim: raise SystemExit("AU-DESSUS de la limite de %.0f Mo" % lim)
