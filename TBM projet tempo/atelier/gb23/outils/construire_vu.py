# -*- coding: utf-8 -*-
"""Réunion des modules et rangement des textures (commun/construire.py), avec une différence : les pixels vont là où l'on regarde.
Un îlot dont aucune face n'est jamais vue (cache/visibles_gb23.npz, étape « faces ») ne garde que FA.PART_CACHEE de sa définition ; FA.DENSITES = {début de nom: facteur} et FA.DENSITE_FINITION = {finition: facteur} règlent le reste.
Sans fichier de visibilité, ou si une pièce a changé depuis, ses îlots gardent leur pleine définition (dit à l'écran).
    blender --background --python construire_vu.py -- <dossier de travail> pieces=<dossier des modules>"""
import sys, os, inspect, runpy
sys.dont_write_bytecode = True
COMMUN = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "commun")); sys.path.insert(0, COMMUN)
import chemin, famille as FA
import numpy as np
import atlas as AT

T = sys.argv[sys.argv.index("--") + 1]; f = os.path.join(T, "cache", "visibles_%s.npz" % FA.NOM); V = np.load(f) if os.path.exists(f) else None; CACHEE = float(getattr(FA, "PART_CACHEE", .25)); PREF = dict(getattr(FA, "DENSITES", {})); CPT = dict(vues=0.0, cachees=0.0, sans=[])
AT.DENSITE.update(getattr(FA, "DENSITE_FINITION", {}))


def facteur(o, comp, nc, a3):
    """facteur de définition de chaque îlot de la pièce"""
    p = next((v for k, v in PREF.items() if o.name.startswith(k)), 1.0)
    if V is None or o.name not in V.files or len(V[o.name]) != len(a3): CPT["sans"].append(o.name); return np.full(nc, p)
    A, B = np.bincount(comp, a3, nc), np.bincount(comp, a3 * V[o.name], nc); vu = B > .004 * np.maximum(A, 1e-9); CPT["vues"] += float(A[vu].sum()); CPT["cachees"] += float(A[~vu].sum()); return np.where(vu, 1.0, CACHEE) * p


AT.facteur = facteur; s = inspect.getsource(AT.range_atlas)
for a, b in (("noms = [m.name for m in me.materials];", "noms = [m.name for m in me.materials]; fv = facteur(o, comp, nc, C['a3']);"),
             ("DENSITE.get(noms[C[\"mi\"][p]], 1.0)) for p in prem])", "DENSITE.get(noms[C[\"mi\"][p]], 1.0)) for p in prem]) * fv"),
             ("fin = noms[C[\"mi\"][prem[i]]]; d = o[\"densite\"] *", "fin = noms[C[\"mi\"][prem[i]]]; d = fv[i] * o[\"densite\"] *"),
             ("c = (fin, NB[i],", "c = (fin, round(float(fv[i]), 3), NB[i],"),
             ("f = garde & (C[\"a3\"] > 1e-4)\n", "f = garde & (C[\"a3\"] > 1e-4); plein_ = facteur(o, ilots(C), ilots(C).max() + 1, C['a3'])[ilots(C)] * np.array([DENSITE.get(me.materials[k].name, 1.0) for k in range(len(me.materials))])[C['mi']]; f = f & (plein_ >= .999 * plein_[f].max())\n"),
             ("* cote / o[\"densite\"])", "* cote / o[\"densite\"] / float(plein_[f].max()))")):
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
exec(compile(s, "range_atlas (variante gb23)", "exec"), AT.__dict__)
runpy.run_path(os.path.join(COMMUN, "construire.py"), run_name="__main__")
print("aires : %.0f in2 dans des îlots vus, %.0f in2 dans des îlots jamais vus ; pièces sans visibilité connue : %s" % (CPT["vues"] / 2, CPT["cachees"] / 2, sorted(set(CPT["sans"])) or "aucune"))
