# -*- coding: utf-8 -*-
"""Contrôle les sons livrés : wav et sound.xml, avec les seules règles essayées dans le jeu le 24/12/2026.

    verifier_sons.py [dossier]      (sans dossier : sortie/sound)
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

import numpy as np

from commun import FE, HAUTEUR_MAX, HAUTEUR_MIN, lire_wav

ICI = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "..", "sortie", "sound")
FAUTES = []


def dit(ok, texte):
    print("%s %s" % ("ok    " if ok else "FAUTE ", texte))
    if not ok:
        FAUTES.append(texte)


R = ET.parse(os.path.join(D, "sound.xml")).getroot()
S = list(R.iter("Sound"))
wavs = {f[:-4] for f in os.listdir(D) if f.endswith(".wav")}
cites = {s.get("FileName") for s in S}
dit(cites == wavs, "%d sons cités, %d wav, aucun en trop ni manquant %s" % (len(cites), len(wavs), sorted(cites ^ wavs) or ""))
mp = [e.get("Name") for e in R.iter("MainPackage")]
dit(len(mp) == 1 and os.path.exists(os.path.join(D, mp[0] + ".PC.PCK")), "paquet principal déclaré, sinon tout est muet : %s" % mp)
pris = [s.get("WwiseEvent") for s in S if s.get("WwiseEvent").startswith("custom_")]
dit(len(set(pris)) == len(pris) and all(1 <= int(p[-2:]) <= 12 for p in pris), "%d emplacements libres, tous différents, de 01 à 12 (muet au-delà)" % len(pris))
dit(all(s.get("WwiseData") == "false" for s in S), "tous déclarés en fichiers wav")

mauvais = []
for s in S:
    for c, bas, haut in (("PitchCurve", HAUTEUR_MIN, HAUTEUR_MAX), ("VolumeCurve", 0, 100)):
        for e in s.iter(c):
            P = [(float(p.get("SimValue")), float(p.get("Output"))) for p in e.iter("Point")]
            if len(P) < 2 or any(a[0] >= b[0] for a, b in zip(P, P[1:])) or any(not bas - 1e-6 <= o <= haut + 1e-6 for _, o in P):
                mauvais.append((s.get("FileName"), c))
    for r in s.iter("Range"):
        if r.get("LowerBound") is None:
            mauvais.append((s.get("FileName"), "plage sans borne basse : muette dans le jeu"))
dit(not mauvais, "courbes croissantes, hauteurs de %.1f à %.1f, volumes de 0 à 100, plages avec borne basse %s" % (HAUTEUR_MIN, HAUTEUR_MAX, mauvais or ""))

uniques = {s.get("FileName") for s in S if s.get("Continuous") == "false" or s.get("WwiseEvent").endswith("_TOUCHDOWN")}
crete, joint, debut, format_ = [], [], [], []
for n in sorted(wavs):
    b = open(os.path.join(D, n + ".wav"), "rb").read(44)
    if not (b[:4] == b"RIFF" and int.from_bytes(b[20:22], "little") == 1 and int.from_bytes(b[22:24], "little") == 1 and int.from_bytes(b[24:28], "little") == FE and int.from_bytes(b[34:36], "little") == 16):
        format_.append(n)
    x = lire_wav(os.path.join(D, n + ".wav"))
    x = np.asarray(x[1] if isinstance(x, tuple) else x, float)
    if np.max(np.abs(x)) > 0.985 or np.max(np.abs(x)) < 1e-3:
        crete.append((n, round(float(np.max(np.abs(x))), 3)))
    if n in uniques:                                   # le jeu saute le premier dixième de seconde d'un son bref
        if np.max(np.abs(x[:int(.1 * FE)])) > 0.02 * np.max(np.abs(x)):
            debut.append(n)
    else:                                              # raccord d'une boucle : pas plus brusque que le reste du son
        d = np.abs(np.diff(x))
        if abs(x[0] - x[-1]) > max(np.percentile(d, 99.9), 2 / 32768):
            joint.append(n)
dit(not format_, "wav mono, 16 bits, %d Hz %s" % (FE, format_ or ""))
dit(not crete, "crêtes entre 0,001 et 0,985 %s" % (crete or ""))
dit(not joint, "%d boucles raccordées sans claquement %s" % (len(wavs - uniques), joint or ""))
dit(not debut, "%d sons brefs avec un dixième de seconde de silence devant %s" % (len(uniques), debut or ""))
print("RESULTAT : " + ("tout est conforme" if not FAUTES else "%d faute(s)" % len(FAUTES)))
sys.exit(1 if FAUTES else 0)
