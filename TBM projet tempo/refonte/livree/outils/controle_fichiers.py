# -*- coding: utf-8 -*-
"""Compare sortie/Raystudio_N530VX a Noir_Integral : liste des fichiers, xml octet pour octet, taille, mode et profondeur des images, relecture complete de chaque PNG, part des pixels changes."""
import hashlib, os, re, sys
import numpy as np
from PIL import Image
import avion as A
Image.MAX_IMAGE_PIXELS = None
N, S = A.LIVREES + "/Noir_Integral", A.SORTIE
def liste(d): return {os.path.relpath(os.path.join(r, f), d).replace("\\", "/"): os.path.join(r, f) for r, _, F in os.walk(d) for f in F}
n, s = liste(N), liste(S); n.update({"texture/" + f: A.TEXTURES + ".NOIR_INTEGRAL/" + f for f in os.listdir(A.TEXTURES + ".NOIR_INTEGRAL") if f.endswith((".png", ".png.xml")) and "APERCU" not in f})      # les images du paquet sont mises par paquet.py : celles du projet font foi
print("Noir_Integral", len(n), "fichiers ; Raystudio", len(s), "fichiers ; absents :", sorted(set(n) - set(s)), "; en trop :", sorted(set(s) - set(n))); bon = set(n) == set(s); h = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest(); tot = [0, 0]
for k in sorted(set(n) & set(s)):
    tot[0] += os.path.getsize(n[k]); tot[1] += os.path.getsize(s[k]); pareil = h(n[k]) == h(s[k])
    if k.endswith(".png"):
        a, b = Image.open(n[k]), Image.open(s[k]); a.load(); b.load(); ia, ib = (open(p, "rb").read(33) for p in (n[k], s[k])); ok = a.size == b.size and a.mode == b.mode and ia[24:26] == ib[24:26]; bon &= ok
        if pareil: print("  identique  ", k, b.size, b.mode); continue
        d = (np.asarray(a).reshape(a.size[1], a.size[0], -1) != np.asarray(b).reshape(b.size[1], b.size[0], -1)).any(-1); print("  %s" % ("modifie    " if ok else "DIFFERENT !"), k, b.size, b.mode, "bits/type", tuple(ib[24:26]), "| %.2f %% des pixels" % (100 * d.mean()), "| Mo %.2f -> %.2f" % (os.path.getsize(n[k]) / 1e6, os.path.getsize(s[k]) / 1e6))
    elif not pareil: print("  texte change", k); bon &= k == "livery.cfg"
print("poids total Mo : Noir %.1f, Raystudio %.1f" % (tot[0] / 1e6, tot[1] / 1e6)); print("BON" if bon else "A CORRIGER")
