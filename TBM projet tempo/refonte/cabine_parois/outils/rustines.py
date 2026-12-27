# -*- coding: utf-8 -*-
"""Mes seules retouches dans les fichiers partages, sous forme « remplace ou s'arrete » : l'ancien texte doit y etre exactement une fois.
applique(nom, texte) -> texte retouche. Sert a l'arbre d'essai (arbre.py) et a la publication (publie.py)."""
import os, re
ICI = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(os.path.dirname(ICI), "src")


def lis(f): return open(f, encoding="utf-8").read()


def entre(s, debut, fin, neuf, quoi):
    """remplace ce qui va de `debut` (compris) a `fin` (non compris) ; chacun doit etre la une seule fois"""
    assert s.count(debut) == 1, (quoi, "debut", s.count(debut)); i = s.index(debut); j = s.find(fin, i + 1); assert j > i, (quoi, "fin"); return s[:i] + neuf + s[j:]


def vitrage(s):
    s = entre(s, "#   Dehors : filet clair, tranche grise sous la glace, second filet clair (FILET_H", "\n\ndef nappe_boucle(", lis(os.path.join(SRC, "bloc_hublot.py")).rstrip("\n") + "\n", "hublot")
    return entre(s, "def cadre_hublot(", "\n\ndef joint_hublot(", lis(os.path.join(SRC, "bloc_cadre.py")).rstrip("\n") + "\n", "cadre")


def lignes(fichier):
    """retouches ligne a ligne : liste de (ancien, nouveau) dans src/<fichier>.json"""
    import json
    f = os.path.join(SRC, fichier + ".json"); return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []


def retire(nom, s):
    """enleve ma version deja publiee, pour que la retouche se repose sur un texte neuf"""
    if nom == "finitions.py" and "    # cabine_parois : " in s: i = s.index("    # cabine_parois : "); m = "    # fin cabine_parois\n"; j = s.index(m) + len(m); s = s[:i] + s[j:]
    if nom == "patine_fus.py" and "def _parois(F):" in s: i = s.index("def _parois(F):"); m = "# fin _parois\n\n\n"; j = s.index(m) + len(m); s = (s[:i] + s[j:]).replace("_parois(F); ", "")
    return s


def harmonise(s):
    """couleur commune des garnitures hautes : LIGHT SAND (205 193 173), palette 4.4 de faits_cabine.md. Hors de mes lignes : a appliquer par l'assembleur (outils/harmonise_garniture.py)"""
    a, b = '"garniture_claire": ((.560, .535, .480),', '"garniture_claire": ((.610, .533, .418),'
    if b in s: return s
    assert s.count(a) == 1, ("garniture_claire", s.count(a)); return s.replace(a, b)


def applique(nom, s):
    s = retire(nom, s)
    if nom == "pieces_fus_vitrage.py": s = vitrage(s)
    for a, b in lignes(nom):
        if b in s: continue                       # deja fait
        assert s.count(a) == 1, (nom, s.count(a), a[:80]); s = s.replace(a, b)
    return s


FICHIERS = ("pieces_fus_vitrage.py", "finitions.py", "patine_fus.py")                 # partages, dans src/fuselage
MIENS = ("pieces_fus_cabine_parois.py", "dessins_fus_cabine_parois.py")
