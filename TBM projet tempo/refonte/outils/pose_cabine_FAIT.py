# -*- coding: utf-8 -*-
"""A lancer une seule fois : range la cabine en quatre modules (poste simple fige, sieges, parois, meubles) et ajoute leurs planches."""
import os, re, shutil
import numpy as np
S = "refonte/avion/src/fuselage/"; os.makedirs("refonte/avion/src/avant_cabine", exist_ok=True)
def patch(f, *P, compile_=True):
    q = "refonte/avion/src/avant_cabine/" + os.path.basename(f)
    if not os.path.exists(q): shutil.copy2(f, q)
    s = open(f, encoding="utf-8").read()
    for x, y in P: assert s.count(x) == 1, (f, s.count(x), x[:90]); s = s.replace(x, y)
    if compile_: compile(s, f, "exec")
    open(f, "w", encoding="utf-8", newline="\n").write(s); print("change", f, len(P))
patch(S + "jeux_fus.py",
  ('    C=dict(nom="cabine", mat="TBM960_CABINE", cote=4096, comp=2048, norm=4096, patine="cabine", mini=.12),\n',
   '    C=dict(nom="parois", mat="TBM960_CABINE_PAROIS", cote=4096, comp=2048, norm=4096, patine="cabine", mini=.10),                 # refonte : garnitures hautes, plafond, arche, cadres de hublot\n'
   '    G=dict(nom="meubles", mat="TBM960_CABINE_MEUBLES", cote=4096, comp=2048, norm=4096, patine="cabine", mini=.07),               # refonte : paroi basse, table, meubles, ecran, prises, soute\n'
   '    K=dict(nom="cabine", mat="TBM960_CABINE", cote=4096, comp=2048, norm=2048, patine="cabine", mini=.12, fige="uv_poste_simple.npz"),      # poste de pilotage simple, provisoire : UV et images de la 0.7.0 gardees telles quelles (module TBM960_POSTE compris), jusqu\'au poste detaille\n'),
  ('LETTRES = "".join(JEUX)', 'LETTRES = "".join(l for l, j in JEUX.items() if not j.get("fige"))      # une planche figee n\'est ni rangee, ni cuite, ni repeinte\nMODULES_CABINE = ("cabine", "sieges", "cabine_parois", "cabine_meubles")      # tout ce qui va dans le modele TBM960_CABINE, avec les pieces marquees dedans=1'))
patch(S + "construire_fus.py", ('        if lots:\n            cote = taille;', '        if lots and JF.JEUX[lettre].get("fige"):                                     # planche gardee telle quelle : UV relevees une fois pour toutes, controlees sommet par sommet\n            Z = np.load(os.path.join(ICI, JF.JEUX[lettre]["fige"])); SC["ppi_" + lettre] = float(Z["ppi"])\n            for o, _ in lots:\n                c = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", c); assert o.name in Z and len(c) == len(Z["co|" + o.name]) and np.abs(c - Z["co|" + o.name]).max() < 2e-5, (o.name, "a change : sa planche est figee"); o.data.uv_layers["UVMap"].data.foreach_set("uv", Z[o.name])\n            print("atlas %-12s fige, %d pieces" % (nom, len(lots)), flush=True)\n        elif lots:\n            cote = taille;'))
patch(S + "mouvement_fus.py", ('coffre cabine equipements empennage karman immat"', 'coffre cabine sieges cabine_parois cabine_meubles equipements empennage karman immat"'))
patch(S + "controle_fus.py", ('cabine=105000,', 'cabine=60000, sieges=110000, cabine_parois=30000, cabine_meubles=32000,'))
i = 'def pieces():\n    choix = os.environ.get("CABINE", "").split(",") if os.environ.get("CABINE") else None; L = []\n    for nom, f in (("sieges", sieges_passagers), ("sieges", sieges_pilotes), ("coque", coque), ("poste", poste), ("divers", divers)):\n        if choix is None or nom in choix: L += f()\n    etiquettes()\n    for d in L:\n        d.setdefault("os_", "FUSELAGE"); d.setdefault("atlas", "C")\n    return L\n'
patch(S + "pieces_fus_cabine.py", (i, '''# ---- refonte : ce fichier ne rend plus que le poste de pilotage simple (planche figee K). Les sieges passagers, les parois et les meubles ont leurs modules : pieces_fus_sieges.py, pieces_fus_cabine_parois.py, pieces_fus_cabine_meubles.py.
SIEGES = ("SIEGES_PASSAGERS", "SURPIQURES_PASSAGERS", "CEINTURES_PASSAGERS", "PIEDS_PASSAGERS", "ACCOUDOIRS_SIEGES")
PAROIS = ("GARNI_HAUT_G", "GARNI_HAUT_D", "PLAFOND", "ARCHE", "BOUCHES_AIR", "PLAFONNIERS", "TRAPPES_OXYGENE")
MEUBLES = ("TABLETTES", "MUR_BAS_G", "MUR_BAS_D", "PLANCHER", "RAILS", "RAILS_TROUS", "ACCOUDOIRS_PAROIS", "ECRAN_CONFORT", "TABLE", "ARMOIRES", "SOUTE_PAROI", "SOUTE_CLOISON", "FILET")


def toutes():
    """toutes les pieces d'avant la refonte, dans l'ordre d'avant : point de depart des modules sieges, parois et meubles."""
    L = sieges_passagers() + sieges_pilotes() + coque() + poste() + divers(); etiquettes()
    for d in L: d.setdefault("os_", "FUSELAGE")
    return L


def part(noms, atlas, listes):
    """pieces dont le nom (sans CABINE_) est dans noms, avec leurs etiquettes, lignes et feux ranges dans listes = (DECORS, LIGNES, FEUX) du module appelant."""
    L = [d for d in toutes() if d["nom"][7:] in noms]; assert len(L) == len(noms), (sorted(set(noms) - {d["nom"][7:] for d in L}), "pieces introuvables"); N = {d["nom"] for d in L}
    for d in L: d.setdefault("atlas", atlas)
    listes[0][:] = [x for x in DECORS if x["sur"] in N]; listes[1][:] = []; listes[2][:] = [x for x in FEUX if x["piece"] in N]; return L


def pieces():
    L = toutes(); L = [d for d in L if d["nom"][7:] not in SIEGES + PAROIS + MEUBLES]; N = {d["nom"] for d in L}; DECORS[:] = [x for x in DECORS if x["sur"] in N]; FEUX[:] = [x for x in FEUX if x["piece"] in N]
    for d in L: d.setdefault("atlas", "K")
    return L
'''))
for m, noms, atlas, doc in (("sieges", "SIEGES", "S", "Quatre sieges passagers : deux intermediaires et deux arriere, accoudoirs, ceintures, pieds (groupe FUSELAGE, planche S, cuir en grain fin, coutures et rubans en bandes)."),
                            ("cabine_parois", "PAROIS", "C", "Garnitures hautes, plafond, arche de soute, bouches d'air, liseuses, plafonniers, trappes d'oxygene (groupe FUSELAGE, planche C)."),
                            ("cabine_meubles", "MEUBLES", "G", "Paroi basse, tablettes, accoudoirs de paroi, table, meubles bas, ecran, plancher, rails, soute et filet (groupe FUSELAGE, planche G ; moquette M et carbone X en matieres repetees).")):
    open(S + "pieces_fus_%s.py" % m, "w", encoding="utf-8", newline="\n").write('''# -*- coding: utf-8 -*-
"""Module `%s` : %s
Point de depart de la refonte du 25/12/2026 : les pieces de la 0.7.0, prises dans pieces_fus_cabine.py (lecture seule). A remplacer une a une par les nouvelles ; garder les noms que d'autres fichiers citent."""
import pieces_fus_cabine as CA

DECORS, LIGNES, FEUX = [], [], []


def pieces():
    return CA.part(CA.%s, "%s", (DECORS, LIGNES, FEUX))
''' % (m, doc, noms, atlas))
Z = np.load("refonte/essais/uv_C_tout.npz"); np.savez_compressed(S + "uv_poste_simple.npz", **{k: Z[k] for k in Z.files if k == "ppi" or k.split("|")[-1].startswith("CABINE_")}); print("UV figees :", len([k for k in Z.files if k.startswith("CABINE_")]))
s = open("fuselage/final/construire_tout.py", encoding="utf-8").read(); a = 'MODULES = "peau vitrage porte_cabine escalier porte_pilote coffre cabine equipements empennage karman immat".split()'; assert s.count(a) == 1
s = s.replace(a, 'MODULES = __import__("re").search(r\'MODULES = "([a-z_ ]+)"\', open(os.path.join(SRC, "mouvement_fus.py"), encoding="utf-8").read()).group(1).split()'); b = '    if m == "coffre": h.update(lit(os.path.join(SRC, "pieces_fus_peau.py")))'; assert s.count(b) == 1
s = s.replace(b, b + '\n    if m in ("sieges", "cabine_parois", "cabine_meubles"): h.update(lit(os.path.join(SRC, "pieces_fus_cabine.py")))'); open("refonte/outils/construire_tout.py", "w", encoding="utf-8", newline="\n").write(s)
patch("refonte/chaine.sh", ('"$SP/fuselage/final/construire_tout.py"', '"$SP/refonte/outils/construire_tout.py"'), compile_=False)
