# -*- coding: utf-8 -*-
"""Ecrit la liste d'etapes de suite.py. python prepare_suite.py <liste.json> groupe:etapes[:option=valeur...] ...
helice:cupfeVT   c construit u cuit p peint f finit e exporte V vues T trous ; prefixe= planche= vues=
cales:dcupefxmVAT  d dessine c construit u cuit p peint e etiquettes f finit x exporte m controle V vues A vues d'avant T trous
tablette:fdrupVtmT  comme tablette.sh, V vues, T trous"""
import sys, os, json
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; R = W + "/refonte"; H = "H:/TBM 980/TBM 960/TBM projet tempo/refonte"; PY = [W + "/venv/Scripts/python.exe", "-X", "utf8", "-B"]; OU = H + "/helice_cales_tablette/outils"; V = H + "/essais/vues"; REF = H + "/avion/reference_model"; TX = H + "/avion/projet/texture"; L = []
def bl(g, nom, py, args, j, env=None): L.append(dict(groupe=g, nom=nom, py=py, args=args, journal=j, env=env or {}))
def cmd(g, nom, c, j, env=None): L.append(dict(groupe=g, nom=nom, cmd=c, journal=j, env=env or {}))
def trous(g, k, modele, *o): bl(g, "trous_" + k, OU + "/trous_vues.py", [H + "/essais/vues/trous", k, "modeles=" + modele] + list(o), V + "/trous_%s.log" % k)
for x in sys.argv[2:]:
    v = x.split("|"); g, et = v[0].split(":"); O = dict(a.split("=", 1) for a in v[1:]); pre = O.get("prefixe", "e9"); niv = O.get("niveau", "0")
    if g == "helice":
        D = H + "/essais/helice"; J = D + "/journaux/"; P = D + "/projet"; S = R + "/avion/src/"; E = dict(ATLAS=O.get("planche", "2048"))
        for l in et:
            if l == "c": bl(g, "construire", S + "construire.py", [D], J + "construire.log", E)
            if l == "u": bl(g, "cuire", S + "cuire.py", [D], J + "cuire.log", E)
            if l == "p": cmd(g, "peindre", PY + [S + "peindre.py", D, P + "/texture"], J + "peindre.log", E)
            if l == "f": bl(g, "finaliser", S + "finaliser.py", [D, P], J + "finaliser.log", E)
            if l == "e": bl(g, "exporter", S + "exporter.py", [P], J + "exporter.log", E)
            if l == "V": bl(g, "vues", OU + "/vues_modele.py", [V, pre + "_", "modeles=%s/model/TBM960_HELICE_LOD%s.gltf@%s@axe:0;%s/TBM960_CAPOT_LOD0.gltf@%s;%s/TBM960_MOTEUR_LOD0.gltf@%s" % (P, niv, O.get("tex", P + "/texture.CONE_NOIR"), REF, TX + ".RAYSTUDIO_N530VX", REF, TX), "helice=" + O.get("vues", "face,troisquarts,nez_pres,decoupe,decoupe_ar,decoupe_av,contre,arriere,dos,dos_pres,pied_ar,pale_av"), "taille=1300x930", "passes=64"], V + "/%s_helice.log" % pre)
            if l == "L": bl(g, "loin", OU + "/vues_modele.py", [V, pre + "L_", "modeles=%s/model/TBM960_HELICE_LOD1.gltf@%s@axe:0;%s/TBM960_CAPOT_LOD1.gltf@%s" % (P, P + "/texture.CONE_NOIR", REF, TX + ".RAYSTUDIO_N530VX"), "vues=loin8:4.6,.35,6.5:0,0,.0:20;loin10:3.2,.35,9.5:0,0,.0:16;loin13:-9.0,.35,9.4:0,0,.0:13", "taille=1300x930", "passes=64"], V + "/%s_loin.log" % pre)
            if l == "T":
                for k, d, q, s, di in (("ref", REF, 0, 2.35, ".8,1.4"), ("petit_pas", P + "/model", 0, 2.35, ".8,1.4"), ("drapeau", P + "/model", 0, .13, ".8"), ("inverse", P + "/model", 0, 3.31, ".8"), ("niv1", P + "/model", 1, 2.35, "3"), ("niv2", P + "/model", 2, 2.35, "8")): trous(g, "helice_" + k, "%s/TBM960_HELICE_LOD%d.gltf@axe:0;%s/TBM960_CAPOT_LOD0.gltf@fond" % (d, q, REF), "cache=PROP_ROTATION", "cams=helice", "dist=" + di, "n=30", "temps=PROPELLER_PITCH:%s" % s)
    if g == "cales":
        D = R + "/essais/cales"; J = D + "/journaux/"; P = D + "/projet"; C = R + "/atelier/commun/"; E = dict(ATLAS=O.get("planche", "2048"), FAMILLE="cales")
        for l in et:
            if l == "d": cmd(g, "dessiner", PY + [C + "dessiner.py", "blocs"], J + "dessine.log", E)
            if l == "c": bl(g, "module", C + "construire.py", [D, "module=blocs", "dans=" + D + "/modules", "brut"], J + "module.log", E); bl(g, "construire", C + "construire.py", [D, "pieces=" + D + "/modules"], J + "construit.log", E)
            if l == "u": bl(g, "cuire", C + "cuire.py", [D, "P"], J + "cuit.log", E)
            if l == "p": cmd(g, "peindre", PY + ["-c", "import os,sys,subprocess\nfor q in ('ALBD','COMP','NORM'):\n    f=sys.argv[1]+'/projet/texture/TBM960_CALES_%s.png'%q\n    if os.path.exists(f): os.remove(f)\nsys.exit(subprocess.run([sys.executable,'-X','utf8','-B',sys.argv[2],sys.argv[1],sys.argv[1]+'/projet/texture','P']).returncode)", D, C + "peindre.py"], J + "peint.log", E)
            if l == "e": cmd(g, "etiquettes", PY + [C + "etiquettes.py", D, P + "/texture"], J + "etiquettes.log", E)
            if l == "f": bl(g, "finaliser", C + "finaliser.py", [D, P], J + "finit.log", E)
            if l == "x": bl(g, "exporter", C + "exporter.py", [P, D + "/cache"], J + "exporte.log", E)
            if l == "m": cmd(g, "controle", PY + ["-c", "import subprocess,sys; subprocess.run([sys.executable,'-X','utf8','-B']+sys.argv[1:])", C + "verifier_famille.py", P + "/model"], J + "verifie.log", E)
            if l == "T":
                for k, d, q, di in (("ref", REF, 0, ".6,1.5"), ("niv0", P + "/model", 0, ".6,1.5"), ("niv1", P + "/model", 1, "2.5"), ("niv2", P + "/model", 2, "6")): trous(g, "cales_" + k, "%s/TBM960_CALES_GAUCHE_LOD%d.gltf" % (d, q), "bas=.06", "dist=" + di, "n=36", "centre=0.05,.05,0")
            for q, k, m, t in (("A", "avant", REF, TX), ("V", pre, P + "/model", P + "/texture")):
                if l != q: continue
                bl(g, "vues_av_" + k, OU + "/vues_modele.py", [V, k + "_", "modeles=%s/TBM960_TRAIN_LOD0.gltf@%s;%s/TBM960_CAPOT_LOD1.gltf@%s;%s/TBM960_CALES_AVANT_LOD%s.gltf@%s@pose:0,-1.3716,-1.17602,0" % (REF, TX, REF, TX, m, niv, t), "vues=cales_av:1.15,-0.10,-0.35:0.06,-1.27,-1.17:40;cales_av_pres:.66,-.98,-.70:.10,-1.31,-1.15:44;cales_av_corde:.52,-1.17,-1.02:.33,-1.33,-1.20:40;cales_av_noeud:-.42,-1.08,-.80:-.18,-1.32,-1.03:36", "sol=-1.3716", "taille=1300x930", "passes=48", "sdir=.9,1.5,1.1"], V + "/%s_cales_av.log" % k)
                bl(g, "vues_pg_" + k, OU + "/vues_modele.py", [V, k + "_", "modeles=%s/TBM960_TRAIN_GAUCHE_LOD0.gltf@%s;%s/TBM960_AILE_GAUCHE_LOD1.gltf@%s;%s/TBM960_CALES_GAUCHE_LOD%s.gltf@%s@pose:1.937,-1.4881,-4.09143,0" % (REF, TX, REF, TX, m, niv, t), "vues=cales_pg:3.25,-.30,-3.15:1.98,-1.40,-4.09:40;cales_pg_pres:2.70,-1.10,-3.62:2.02,-1.43,-4.06:44", "sol=-1.4881", "taille=1300x930", "passes=48", "sdir=1.2,1.5,.6"], V + "/%s_cales_pg.log" % k)
    if g == "tablette":
        SRC = H + "/tablette/src/"; TR = H + "/tablette/travail"; J = TR + "/journal."; SO = O.get("sortie", H + "/essais/tablette"); TA = O.get("planche", "4096"); py = lambda *a: PY + ["-c", "import os,sys,subprocess; os.chdir(sys.argv[1]); sys.exit(subprocess.run([sys.executable,'-X','utf8','-B']+sys.argv[2:]).returncode)", SRC] + list(a)
        for l in et:
            if l == "f": cmd(g, "forme", py("fabrique_tablette.py", SO, "place.json", "0"), J + "forme.log")
            if l == "d": bl(g, "deplie", SRC + "cuit_tablette.py", [TR, "etapes=d"], J + "deplie.log")
            if l == "r": cmd(g, "range", py("range_uv.py", TR, "apercu=" + TR + "/uv.png"), J + "range.log")
            if l == "u": bl(g, "cuit", SRC + "cuit_tablette.py", [TR, "etapes=u", "taille=" + TA, "ech=" + O.get("ech", "48")], J + "cuit.log")
            if l == "p": cmd(g, "peint", py("peint_tablette.py", SO + "/texture", "reduit=1024"), J + "peint.log")
            if l == "t": cmd(g, "niveaux", py("fabrique_tablette.py", SO, "place.json"), J + "tout.log")
            if l == "m": cmd(g, "controle", py("-c", "import subprocess,sys; subprocess.run([sys.executable,'-X','utf8','-B','verifie_tablette.py',sys.argv[1]])", SO), J + "controle.log")
            if l == "T":
                for k, d, q, di in (("ref", REF, 0, ".45"), ("niv0", SO + "/model", 0, ".45"), ("niv1", SO + "/model", 1, "1.2"), ("niv2", SO + "/model", 2, "3")): trous(g, "tablette_" + k, "%s/TBM960_TABLETTE_LOD%d.gltf" % (d, q), "bas=-1", "dist=" + di, "n=50", "centre=.506,.393,-3.405", "temps=TAB_CORPS:3.3333,TAB_GRIFFES:3.3333", "cache=TAB_LOGEMENT", "champ=40")
            if l == "V": bl(g, "vues", OU + "/vues_modele.py", [V, pre + "_", "modeles=%s/model/TBM960_TABLETTE_LOD%s.gltf@%s/texture" % (SO, niv, SO), "vues=" + open(H + "/essais/tablette/vues.txt").read().replace("\r", "").replace("\n", "").strip(), "temps=TAB_CORPS:3.3333,TAB_GRIFFES:3.3333", "passes=48", "taille=1300x930", "sdir=-.5,1.0,-.9", "soleil=2.2", "ciel=1.0", "cache=TAB_LOGEMENT"], V + "/tab_%s.log" % pre)
json.dump(L, open(sys.argv[1], "w", encoding="utf-8"), indent=1); print(len(L), "etapes :", " ".join(e["groupe"] + "/" + e["nom"] for e in L))
