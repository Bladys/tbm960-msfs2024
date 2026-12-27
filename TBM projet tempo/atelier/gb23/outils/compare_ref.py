# -*- coding: utf-8 -*-
"""Nos images REF_<nom>.png (studio.py appareil=...) à côté des images de référence, même cadrage ; troisième image : la nôtre, avec les contours de la référence en rouge.
    python compare_ref.py <dossier des REF_*.png> <dossier de sortie> [haut=760]"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
A = sys.argv[1:]; D, S = A[:2]; Q = dict(a.split("=", 1) for a in A[2:]); H = int(Q.get("haut", 760)); R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "refs"); os.makedirs(S, exist_ok=True)
for n, f in (("photo", "photo_gb23.png"), ("fourni", "fourni_02-groupe.png"), ("fourni_ar", "fourni_05-autre-face.png")):
    p = os.path.join(D, "REF_%s.png" % n)
    if not os.path.exists(p): continue
    a, b = Image.open(os.path.join(R, f)).convert("RGB"), Image.open(p).convert("RGB"); w = round(a.width * H / a.height); a, b = a.resize((w, H), Image.LANCZOS), b.resize((w, H), Image.LANCZOS)
    g = np.asarray(a.convert("L").filter(ImageFilter.GaussianBlur(1.0)), float); e = np.hypot(*np.gradient(g)); e = np.clip((e - 5) / 14, 0, 1)[..., None]; c = np.asarray(b, float) * .75 + 60; c = np.clip(c * (1 - e) + np.array([225.0, 20, 20]) * e, 0, 255).astype(np.uint8)
    o = Image.new("RGB", (3 * w + 16, H), "white")
    for k, i in enumerate((a, b, Image.fromarray(c))): o.paste(i, (k * (w + 8), 0))
    o.save(os.path.join(S, "ref_%s.png" % n)); print("ecrit", os.path.join(S, "ref_%s.png" % n), o.size)
