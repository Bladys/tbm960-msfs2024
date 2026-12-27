# -*- coding: utf-8 -*-
"""pose.py (dans Blender) : origines, attaches et mouvements des pieces mobiles de la coque. pose.tout(objets)"""
from monte import *
import pieces as P
def tout(O, ecrit=True):
    J = json.load(open(W + "pivots.json")); n = {o.name: o for o in O}; v = lambda x: np.array(x, float); P.MOUVEMENTS.clear()
    def rot_(nom, axe, piv, pos, rappel=False):
        if nom not in n: return
        pivote(n[nom], piv, z=axe); P.note_mouvement(nom, "rotation", axe, piv, pos, rappel)
    ps = J["PS"]; e, p = v(ps["axe"]), v(ps["pivot"]); rot_("SUP_032_01", e, p, {"RELEVE": 0, "BAISSE": -62}); rot_("SUP_032_02", e * [1, -1, -1], p * [-1, 1, 1], {"RELEVE": 0, "BAISSE": -62})
    pt = ((25.30, -4.10, -114.40), (25.60, 7.80, -113.20)); ax = v(pt[1]) - v(pt[0]); rot_("POR_013", ax / np.linalg.norm(ax), v(pt[0]), {"FERMEE": 0, "OUVERTE": -119})
    for nom, u in (("DRO_011", (.861, 0, .509)), ("GAU_034", (-.861, 0, .509))):
        if nom not in n: continue
        b = J["BO"][nom]; a = v(b["axe"]); u = v(u); u = u - (u @ a) * a; u /= np.linalg.norm(u); w = np.cross(a, u); pivote(n[nom], v(b["pivot"]), z=a, x=u); P.note_mouvement(nom, "rotation", u, b["pivot"], {"BAS": -18, "NEUTRE": 0, "HAUT": 18}); P.note_mouvement(nom, "rotation", w, b["pivot"], {"DROITE": -18, "NEUTRE": 0, "GAUCHE": 18})
    c = J["CP"]
    if "POR_010" in n: b = c["POR_010"]; pivote(n["POR_010"], v(b["pivot"]), z=-v(b["axe"])); P.note_mouvement("POR_010", "translation", b["axe"], b["pivot"], {"RELACHE": 0, "APPUYE": 3.5}, True)
    if "POR_011" in n: b = c["POR_011"]; pivote(n["POR_011"], v(b["pivot"]), z=v(b["axe"])); P.note_mouvement("POR_011", "rotation", b["axe"], b["pivot"], {"FERME": 0, "OUVERT": -87.5}); P.note_mouvement("POR_011", "translation", [-1, 0, 0], b["pivot"], {"RENTRE": 0, "TIRE": 3.0}, True)
    for k in [k for k in n if k.startswith("POR_012_") and k in c]: b = c[k]; pivote(n[k], v(b["pivot"])); P.note_mouvement(k, "translation", b["axe"], b["pivot"], {"VERROUILLE": 0, "OUVERT": b["course"]})
    for k in n:
        if k.startswith("POR_01") and k != "POR_013" or k in ("GAU_034", "DIV_001"): P.attache(n[k], "POR_013")
    if ecrit: P.ecrit_mouvements("coque")
    return P.MOUVEMENTS
