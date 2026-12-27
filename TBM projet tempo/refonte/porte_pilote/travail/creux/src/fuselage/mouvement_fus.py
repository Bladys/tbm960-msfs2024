# -*- coding: utf-8 -*-
"""Articulation du fuselage : reunit la cinematique commune (cotes_fuselage.etat) et celle de chaque module (mouv_fus_<module>.py). numpy seul, sans Blender.

Un module qui a des pieces mobiles ecrit mouv_fus_<module>.py :
  GROUPES = {"POIGNEE_CAB_EXT": dict(anim="cabine", parent="PORTE_CABINE", origine=(x, y, a)), ...}      # origine : un point de l'axe de rotation, dans H, etat ferme
  def pose(M, e): return {"POIGNEE_CAB_EXT": matrice 4x4, ...}      # M : matrices deja calculees (dont F.etat) ; e : dict des avancements ; identite quand tout est ferme
La matrice d'un groupe est absolue dans H : position = matrice @ position de l'etat ferme."""
import os, importlib
import numpy as np
import cotes_fuselage as F
ICI = os.path.dirname(os.path.abspath(__file__)); MODULES = "peau vitrage porte_cabine escalier porte_pilote coffre cabine sieges cabine_parois cabine_meubles equipements empennage karman immat".split()
CLES = dict(cabine=0., pilote=0., soute=0., gpu=0., issue=0., oxygene=0., direction=0., profondeur=0., tab_dir=0., tab_prof=0.)      # ouvrants : 0 ferme, 1 ouvert ; gouvernes : degres (direction + = droite, profondeur + = a cabrer)
GROUPES = {"FUSELAGE": dict(anim=None, parent=None, origine=(0, 0, 0)),
           "PORTE_CABINE": dict(anim="cabine", parent="FUSELAGE", origine=F.AXES["PORTE_CABINE"][0]), "ESCALIER": dict(anim="cabine", parent="FUSELAGE", origine=F.AXES["ESCALIER"][0]), "RAMPE": dict(anim="cabine", parent="FUSELAGE", origine=F.AXES["RAMPE"][0]),
           "PORTE_PILOTE": dict(anim="pilote", parent="FUSELAGE", origine=F.AXES["PORTE_PILOTE"][0]), "PORTE_SOUTE": dict(anim="soute", parent="FUSELAGE", origine=F.AXES["PORTE_SOUTE"][0])}
_MODS = []
for m in MODULES:
    if os.path.exists(os.path.join(ICI, "mouv_fus_%s.py" % m)):
        try:
            q = importlib.import_module("mouv_fus_" + m); _MODS.append((m, q)); GROUPES.update(getattr(q, "GROUPES", {}))
        except Exception as x:                    # un voisin en cours d'ecriture ne doit pas bloquer les autres
            print("mouvement du module", m, "illisible :", repr(x)[:160])


def etat(**e):
    """matrices 4x4 de tous les groupes."""
    inconnu = set(e) - set(CLES); assert not inconnu, inconnu; e = {**CLES, **e}; M = F.etat(cabine=e["cabine"], pilote=e["pilote"], soute=e["soute"])
    for m, q in _MODS:
        try:
            M.update(q.pose(M, e))
        except Exception as x:
            print("pose du module", m, ":", repr(x)[:160])
    for g in GROUPES:
        if g not in M: M[g] = np.eye(4)
    return M


def lit(texte):
    """'cabine:1,pilote:.5' -> dict."""
    return {k: float(v) for k, v in (q.split(":") for q in texte.split(",") if q)}


if __name__ == "__main__":
    M = etat(); print(len(GROUPES), "groupes ;", "tous a l'identite ferme" if all(np.abs(m - np.eye(4)).max() < 1e-9 for m in M.values()) else [g for g, m in M.items() if np.abs(m - np.eye(4)).max() >= 1e-9])
