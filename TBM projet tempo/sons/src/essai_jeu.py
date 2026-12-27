# -*- coding: utf-8 -*-
"""Prépare l'essai du mélange dans le jeu ouvert : remplit une place de réserve (Essai S1 à S6) sans changer la taille d'aucun fichier.

    essai_jeu.py S1            le mélange complet
    essai_jeu.py S2 attributs  notes d'essai : gauche/droite, position, cône, très petits volumes
"""
import os
import sys

import numpy as np

import faire_sons as F
from commun import FE, ecrire_wav

DUREE, TAILLE = 10, 90000


def dix_secondes(x):
    n = DUREE * FE
    return np.concatenate([x, np.zeros(n - x.size)]) if x.size < n else x[:n]


def boucler(x):
    """Une boucle plus courte est répétée un nombre entier de fois puis étirée d'un rien pour tenir juste 10 s."""
    n = DUREE * FE
    if x.size == n:
        return x
    fois = max(1, round(n / x.size))
    t = np.arange(n) * (x.size * fois / n)
    i = np.floor(t).astype(int)
    return x[i % x.size] * (1 - (t - i)) + x[(i + 1) % x.size] * (t - i)


def main():
    code = sys.argv[1]
    dossier = os.path.join(F.ICI, "..", "en_jeu", "places", code)
    os.makedirs(dossier, exist_ok=True)
    paquet = "Rays_TBM960" + code
    noms = {}
    if len(sys.argv) > 2 and sys.argv[2] == "attributs":
        t = np.arange(DUREE * FE) / FE
        notes = [(3000, ""), (3200, 'Panning="-10000"'), (3400, 'Panning="10000"'), (3600, 'Panning="-3000"'), (3800, 'PositionX="-4"'), (4000, 'PositionX="4"'),
                 (4200, 'ViewPoint="Outside" ConeHeading="0" InsideConeAngle="60" OutsideConeAngle="120" OutsideConeVolume="9400"'),
                 (4400, 'ViewPoint="Outside" ConeHeading="0" InsideConeAngle="60" OutsideConeAngle="120" OutsideConeVolume="5000"'),
                 (4600, 'NodeName="ROUE_GAUCHE"'), (4800, 'PositionY="-4"')]
        L = []
        for i, (f, a) in enumerate(notes):
            ecrire_wav(os.path.join(dossier, "p%02d.wav" % (i + 1)), 0.02 * np.sin(2 * np.pi * f * t))
            L.append('\t\t<Sound WwiseData="false" WwiseEvent="custom_sound_%02d" FileName="p%02d" %s/>' % (i + 1, i + 1, a))
        for k, v in enumerate((10, 1, 0.1, 0.01)):
            f = 5000 + 200 * k
            i = len(notes) + k + 1
            ecrire_wav(os.path.join(dossier, "p%02d.wav" % i), 0.3 * np.sin(2 * np.pi * f * t))
            L.append('\t\t<Sound WwiseData="false" WwiseEvent="custom_sound_%02d" FileName="p%02d"><VolumeCurve SimVar="SIM ON GROUND" Units="BOOLEAN" Index="0"><Point SimValue="0" Output="%s"/>'
                     '<Point SimValue="1" Output="%s"/></VolumeCurve></Sound>' % (i, i, v, v))
        xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<SoundInfo Version="1.0">\n\t<WwisePackages>\n\t\t<MainPackage Name="%s"/>\n\t</WwisePackages>\n\t<AlwaysPlaySounds>\n' % paquet
               + "\n".join(L) + "\n\t</AlwaysPlaySounds>\n</SoundInfo>\n")
    else:
        w = F.calculer(ecrire=False)
        uniques = {s["fichier"] for s in F.SONS if s["unique"]}
        for i, (nom, x) in enumerate(w.items()):
            noms[nom] = "p%02d" % (i + 1)
            ecrire_wav(os.path.join(dossier, noms[nom] + ".wav"), dix_secondes(x) if nom in uniques else boucler(x))
        xml = F.texte_xml(paquet, noms)
    b = xml.replace("\n", "\r\n").encode("utf-8")
    assert len(b) <= TAILLE, len(b)
    open(os.path.join(dossier, "sound.xml"), "wb").write(b + b"\n" * (TAILLE - len(b)))
    tailles = {os.path.getsize(os.path.join(dossier, f)) for f in os.listdir(dossier) if f.endswith(".wav")}
    print(code, len(noms) or "essai d'attributs", "xml", len(b), "octets utiles ; tailles des wav :", tailles)


if __name__ == "__main__":
    main()
