# -*- coding: utf-8 -*-
"""Tour complet du module cabine_meubles dans un seul Blender (refonte/sieges/enchaine.py).  tour.py <definition> <etapes : c construit, u cuit, r relief, p peint, f finit, k controles, a b s t vues, n niveau 1> <dossier dans images/>      journaux : essais/cabine_meubles_b/journaux"""
import json, os, sys
N, ET, P = sys.argv[1:4]; R = os.environ["W"] + "/refonte"; SF = R + "/avion/src/fuselage"; Z = R + "/cabine_meubles"; E = R + "/essais/cabine_meubles_b"; J = E + "/journaux/"; T = E + "/projet/texture"; F = E + "/projet/TBM960_FUSELAGE.blend"; O = Z + "/images/" + P; os.makedirs(O, exist_ok=True); L = []; env = dict(ATLAS=N)
def s(j, script, *a, **k): L.append(dict(journal=J + j + ".log", script=script, args=list(a), env=env, **k))
LU = ["passes=40", "expo=.5", "lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14", "contexte=%s/avion/projet/TBM960_FUSELAGE.blend" % R]; SANS = "sans=CABINE_SIEGES,CABINE_PIEDS,CABINE_CEINTURES,CABINE_ACCOUDOIRS_SIEGES,CABINE_SURPIQURES"
def v(j, f, pre, *a): s(j, Z + "/src/regarde_m.py", f, O + "/" + pre, *a, *LU, libre=1)
if "c" in ET: s("construit", SF + "/construire_fus.py", E, "modules=cabine_meubles", "nom=fus1.blend")
if "u" in ET: s("cuit", SF + "/cuire_fus.py", E, "G")
if "r" in ET: s("relief", Z + "/src/relief_meubles.py", E, python=1)
if "p" in ET: s("peint", SF + "/peindre_fus.py", E, T, "G", python=1); s("etiquettes", SF + "/etiquettes_fus.py", E, T, python=1, libre=1)
if "f" in ET: s("finit", SF + "/finaliser_fus.py", E, E + "/projet")
if "a" in ET: v("vues_a", F, "a", "cams=table,gros,volet,aile_ar,bout_po,bras_av,arriere,avant,assis,sol,couture,ecran,ass_devant,ass_gauche,ass_table")
if "b" in ET: v("vues_b", F, "b", "cams=debout,seuil", "calees=p02av,p02ar,p06,p07,p21d,p21g", "etat=cabine:1")
if "s" in ET: v("vues_s", F, "s", "cams=rang_d,rang_g,soute_b,soute_d,ancre,prise,meuble,table", SANS)
if "t" in ET: v("vues_t", F, "ouverte", "table=1", "cams=table,assis", "calees=p07,p21d")
if "k" in ET:
    s("controle", SF + "/controle_fus.py", E + "/fus1.blend", "cabine_meubles", libre=1)
    for e in ("cabine", "issue"): s("collisions_" + e, SF + "/collisions_fus.py", E + "/fus1.blend", "module=cabine_meubles", "min=.04", "etats=" + e, libre=1)
if "n" in ET: s("niveau1", Z + "/src/niveau.py", F, E + "/projet/niveau1.blend", libre=1); v("vues_n", E + "/projet/niveau1.blend", "n1", "cams=loin8,loin10,loin13,seuil,table", "etat=cabine:1")
json.dump(L, open(E + "/plan.json", "w", encoding="utf-8"), indent=1); print(E + "/plan.json")
