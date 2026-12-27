# -*- coding: utf-8 -*-
"""Repartition d'une piece de l'inventaire dans les quatre modeles (memes regles que exporter_fus.py)."""
CABINE = ("cabine", "sieges", "cabine_parois", "cabine_meubles")
def module(n, I):
    r = I["pieces"][n]; m = r["props"]["module"]; nd = r["noeud"]; cle = I["noeuds"][nd]["cle"] if nd else None
    if cle in ("direction", "profondeur", "tab_dir", "tab_prof"): return "EMPENNAGE"
    if cle == "oxygene": return "FUSELAGE"
    if cle or r["etire"]: return "PORTES"
    if m in CABINE or r["props"].get("dedans"): return "CABINE"
    if m == "empennage" or r["props"]["atlas"] == "J": return "EMPENNAGE"
    if m in ("porte_cabine", "escalier", "porte_pilote", "coffre") or n.startswith("ISSUE_"): return "PORTES"
    return "FUSELAGE"
