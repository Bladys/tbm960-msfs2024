import os
def ed(f, L):
    t = open(f, encoding="utf-8").read()
    for a, b, *n in L: n = n[0] if n else 1; assert t.count(a) == n, (f, t.count(a), a[:100]); t = t.replace(a, b)
    if f.endswith(".py"): compile(t, f, "exec")
    open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f); print("ok", f)
O = "outils/"
ed(O + "morceaux.py", [('import gltf_ecrit\nMODELES = ICI + "/../../../avion/projet/model/"', 'sys.path.insert(0, ICI); import gltf_ecrit, lieux\nMODELES = lieux.AVION + "/model/"')])
ed(O + "propre.py", [('ICI + "/../../../avion/src"]\nimport gltf_ecrit', 'ICI]\nimport lieux; sys.path.append(lieux.SRC_AVION)\nimport gltf_ecrit')])
ed(O + "degage.py", [('import gltf_ecrit, morceaux as MO\nMOD = ICI + "/../projet/model/"', 'import gltf_ecrit, morceaux as MO, lieux\nMOD = lieux.DST + "/model/"'), ('F = ["TBM960_COCKPIT_LOD0.gltf", "TBM960_FUSELAGE_LOD0.gltf", "TBM960_TABLETTE_LOD0.gltf"]', 'F = ["TBM960_%s_LOD0.gltf" % m for m in ["COCKPIT", *lieux.VUS_DU_POSTE, "TABLETTE"]]')])
ed(O + "croquis.py", [('import gltf_ecrit, vues\nMOD = I + "/projet/model/"; TEX = I + "/projet/texture/"', 'import gltf_ecrit, vues, lieux\nMOD = lieux.DST + "/model/"; TEX = lieux.DST + "/texture/"'), ('O.get("modules", "FUSELAGE,COCKPIT,TABLETTE")', 'O.get("modules", ",".join(lieux.VUS_DU_POSTE + ["COCKPIT", "TABLETTE"]))')])
ed(O + "tablette.py", [('import gltf_ecrit, morceaux as MO, degage\nMOD = ICI + "/../projet/model/"\nMONTE = .68 ', 'import gltf_ecrit, morceaux as MO, degage, lieux, cabine\nMOD = lieux.DST + "/model/"\nMONTE = 0. if cabine.PORTE == "fuselage" else .68 '), ("passeraient dessous\n", "passeraient dessous. Porte de l'avion gardee : la tablette garde sa place\n"),
    ('for f in ("TBM960_COCKPIT_LOD0.gltf", "TBM960_FUSELAGE_LOD0.gltf"):', 'for f in ["TBM960_%s_LOD0.gltf" % m for m in ["COCKPIT", *lieux.VUS_DU_POSTE]]:'), ('f = ICI + "/../travail/tablette.json"', 'f = lieux.TRAVAIL + "/tablette.json"')])
ed(O + "restes.py", [('import croquis as C\n', 'import croquis as C, cabine, lieux\n'), ('C.charge(["FUSELAGE"], set())', 'C.charge(lieux.VUS_DU_POSTE, set())'),
    ('PERMIS = {', 'PORTE = ("PORTE_PILOTE_MESH", "PP_", "VITRE_PILOTE")        # porte pilote de l\'avion, gardee entiere\nPERMIS = {'),
    ("            for q, p, w in zip(Q[y, x], X, e):\n                if p[2] > -152.0:", '''            arbre, nm = cabine.semis(); dp, ip = arbre.query(X); colle = (dp < .3) & np.isin(nm[ip], cabine.garde_devant())      # joues du cadre de la porte et degivrage : gardes expres
            for q, p, w, c in zip(Q[y, x], X, e, colle):
                n_, m_ = A[q][:2]
                if c or cabine.PORTE == "fuselage" and (n_.startswith(PORTE) or p[0] > 17.5 and -151 < p[2] < -112 and m_.startswith(("TBM960_OUVRANTS", "TBM960_PORTES_INT"))): continue
                if p[2] > -152.0:'''),
    ('open(ICI + "/../travail/restes.json.neuf"', 'open(lieux.TRAVAIL + "/restes.json.neuf"'), ('os.replace(ICI + "/../travail/restes.json.neuf", ICI + "/../travail/restes.json")', 'os.replace(lieux.TRAVAIL + "/restes.json.neuf", lieux.TRAVAIL + "/restes.json")')])
ed(O + "parite.py", [('T = I + "/../.."; VIEUX = T + "/avion/projet/model/TBM960_POSTE.xml"; NEUF = I + "/projet/model/TBM960_COCKPIT.xml"', 'sys.path.insert(0, ICI); import lieux; VIEUX = lieux.T + "/avion/projet/model/TBM960_POSTE.xml"; NEUF = lieux.DST + "/model/TBM960_COCKPIT.xml"; I = lieux.RACINE'), ('os.walk(T + "/avion/projet/paquet/PackageSources")', 'os.walk(lieux.AVION + "/paquet/PackageSources")')])
ed(O + "allege.py", [('ICI + "/../travail/reduites/"', 'os.path.dirname(ICI) + "/travail/reduites/"')])
ed(O + "essai.py", [('import os, re, uuid\n', 'import os, re, sys, uuid\n'), ('MOI = os.path.dirname(ICI); DE = MOI + "/projet/paquet"; VERS = MOI + "/essai/paquet"', 'sys.path.insert(0, ICI); import lieux; DE = lieux.DST + "/paquet"; VERS = lieux.ESSAI + "/paquet"')])
ed(O + "porte.py", [('d = gltf_ecrit.Doc(f); r = courbe(d, "POR_013")', 'd = gltf_ecrit.Doc(f); r = courbe(d, "POR_013")'), ('"TBM960_FUSELAGE_LOD0.gltf"', 'lieux.MODELES_PORTE + "_LOD0.gltf"'), ("import gltf_ecrit, morceaux as MO\n", "import gltf_ecrit, morceaux as MO, lieux\n"),
    ("\ndef suit(dossier):", '''
PARTENT = ("POR_010", "POR_011", "POR_012", "POR_013", "GAU_034", "DIV_001", "GRAVURES_POR_013")


def retire(jeu):
    """La porte pilote est celle de l'avion (cabine.PORTE = "fuselage") : garniture POR_013 et tout ce qu'elle porte (bouton, levier, reperes, bouche d'air) quittent l'export du poste, modeles, animations et listes. Sans effet si la coque ne les livre plus. Rend les noms retires."""
    import json; parti = set()
    for f in sorted(glob.glob(jeu + "/model/TBM960_COCKPIT_LOD*.gltf")):
        d = gltf_ecrit.Doc(f); j = d.j; N = j["nodes"]; S = {i for i, n in enumerate(N) if n["name"].startswith(PARTENT)}; pile = list(S)
        while pile:
            for c in N[pile.pop()].get("children", []): S.add(c); pile.append(c)
        if not S: continue
        noms = {N[i]["name"] for i in S}; parti |= noms
        for a in j.get("animations", []): a["channels"] = [c for c in a["channels"] if c["target"]["node"] not in S]
        j["animations"] = [a for a in j.get("animations", []) if a["channels"]]
        for a in j["animations"]:                              # un echantillon sans canal ne sert plus
            u = sorted({c["sampler"] for c in a["channels"]}); a["samplers"] = [a["samplers"][k] for k in u]
            for c in a["channels"]: c["sampler"] = u.index(c["sampler"])
        for i in range(len(N)):
            if "children" in N[i]: N[i]["children"] = [c for c in N[i]["children"] if c not in S] if i not in S else []
            if not N[i].get("children", 1): del N[i]["children"]
        d.retire_noeuds(noms); d.ecrit(f)
    f = jeu + "/noeuds.json"; K = json.load(open(f, encoding="utf-8")); parti |= {n for n in K if n.startswith(PARTENT)}
    if parti:
        for f in ("noeuds.json", "animations.json", "mouvements.json"):
            p = jeu + "/" + f
            if not os.path.exists(p): continue
            x = json.load(open(p, encoding="utf-8")); y = {k: v for k, v in x.items() if not k.startswith(PARTENT)} if isinstance(x, dict) else [v for v in x if not str(v.get("noeud", "")).startswith(PARTENT)]
            open(p + ".neuf", "w", encoding="utf-8", newline="\\n").write(json.dumps(y, ensure_ascii=False, indent=1)); os.replace(p + ".neuf", p)
    return sorted(parti)


def suit(dossier):''')])
ed(O + "lampes.py", [('r = objet + "/attachments/Rays/TBM960_Fuselage/config/systems.cfg"; t = lit(r)', 'import lieux; r = objet + "/attachments/Rays/%s/config/systems.cfg" % lieux.DOSSIER[lieux.MODELES_CABINE]; t = lit(r)')])
ed("integre.py", [
    ('PRISES = True ', 'PORTE_PILOTE = "fuselage"  # porte pilote et son cadre : ceux de l\'avion, entiers ; "poste" : ancien essai avec la garniture POR_013 de la coque (0.7.0 seulement)\nPRISES = True '),
    ('ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\\\", "/"); D = os.path.dirname(ICI); T = os.path.dirname(D); SRC = T + "/avion/projet"; DST = ICI + "/projet"; JEU = ICI + "/travail/jeu"', 'ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\\\", "/"); sys.path.insert(0, ICI + "/outils"); import lieux; from lieux import D, T, DST, JEU, TRAVAIL; SRC = lieux.AVION'),
    ('sys.dont_write_bytecode = True; sys.path.insert(0, ICI + "/outils"); voulus', 'sys.dont_write_bytecode = True; voulus'),
    ('ICI + "/travail/laisses_de_cote.json"', 'TRAVAIL + "/laisses_de_cote.json"'), ('ICI + "/travail/prises', 'TRAVAIL + "/prises', 2), ('ICI + "/travail/tablette"', 'TRAVAIL + "/tablette"'), ('ICI + "/essai/GELE"', 'lieux.ESSAI + "/GELE"'),
    ('ICI + "/travail/etat.json', 'TRAVAIL + "/etat.json', 3),
    ('dit("copie de l\'avion 0.7.0 : %d fichiers', 'dit("copie de l\'avion " + ("refonte (fuselage en %d modeles)" % len(lieux.MODELES) if lieux.COUPE else "0.7.0") + " : %d fichiers'),
    ('import propre, porte, lampes; propre.tout(JEU + "/model"); suivie = porte.suit(JEU + "/model")', 'import propre, porte, lampes, cabine; cabine.PORTE = PORTE_PILOTE; propre.tout(JEU + "/model"); L = porte.retire(JEU) if PORTE_PILOTE == "fuselage" else []; suivie = porte.suit(JEU + "/model") if PORTE_PILOTE == "poste" else []\n    if L: dit("porte pilote : celle de l\'avion ; retires du poste : " + ", ".join(L))'),
    ('import tablette; n = tablette.monte(', 'import tablette, cabine; n = tablette.monte('),
    ('; dit("tablette remontee de %.0f mm', ' if tablette.MONTE else 0; n and dit("tablette remontee de %.0f mm'),
    ('os.makedirs(DST, exist_ok=True); dernier_export()', 'os.makedirs(DST, exist_ok=True); os.makedirs(TRAVAIL, exist_ok=True); import cabine; cabine.PORTE = PORTE_PILOTE; dernier_export()'),
    ('def textes():', '''def lueur_tablette():
    """La vitre de la tablette n'avait aucune regle de lumiere : 20 000 cd/m2 jour et nuit. Celle des autres ecrans, livree par la zone g3000."""
    sys.path.insert(0, D + "/g3000/outils"); import lueur_tablette as LT; n = 0
    for r in ("model/TBM960_TABLETTE.xml", "model_jeu/TBM960_TABLETTE.xml", OBJET + "/attachments/Rays/TBM960_Tablette/model/TBM960_TABLETTE.xml"):
        if os.path.exists(DST + "/" + r): t = open(DST + "/" + r, encoding="utf-8", newline="").read(); u = LT.pose(t); n += u != t; ecrit(r, u)
    dit("vitre de la tablette : meme loi de lumiere que les autres ecrans (%d fichiers)" % n)


def textes():'''),
    ('if G3000: ecrans_g3000(); textes(); sons_g3000()', 'if G3000: ecrans_g3000(); textes(); sons_g3000(); lueur_tablette()'),
    ('for r in ("model/%s.xml" % NOM, MOD', 'for r in ("model/%s.xml" % NOM, MOD'),
    ('porte=PORTE', 'porte=PORTE', 0), ('cabine=CABINE, fait=FAIT', 'cabine=CABINE, porte=PORTE_PILOTE, avion=SRC, fait=FAIT')])
ed("controle.py", [
    ('import collections, glob, json, os, re, subprocess, sys, time\nICI = os.path.dirname(os.path.abspath(__file__)).replace("\\\\", "/"); D = os.path.dirname(ICI); T = os.path.dirname(D); P = ICI + "/projet"; J = ICI + "/journaux";', 'import collections, glob, json, os, re, subprocess, sys, time\nICI = os.path.dirname(os.path.abspath(__file__)).replace("\\\\", "/"); sys.path.insert(0, ICI + "/outils"); import lieux; from lieux import D, T, AVION; P = lieux.DST; J = lieux.JOURNAUX; SA = os.path.relpath(lieux.SRC_AVION, T).replace("\\\\", "/");'),
    ('sys.dont_write_bytecode = True; sys.path.insert(0, ICI + "/outils")\n', 'sys.dont_write_bytecode = True\n'),
    ('ICI + "/travail/etat.json"', 'lieux.TRAVAIL + "/etat.json"', 3), ('ICI + "/travail/restes.json"', 'lieux.TRAVAIL + "/restes.json"'), ('ICI + "/travail/tablette.json"', 'lieux.TRAVAIL + "/tablette.json"'), ('ICI + "/travail/jeu/noeuds.json"', 'lieux.JEU + "/noeuds.json"'),
    ('T + "/avion/projet', 'AVION + "', 5), ('("avion/src/', '(SA + "/', 5), ('T + "/avion/src"', 'lieux.SRC_AVION'),
    ('ICI + "/essai/paquet/Packages"', 'lieux.ESSAI + "/paquet/Packages"'),
    ('"%d fichiers lourds partages avec 0.7.0', '"%d fichiers lourds partages avec l\'avion de depart'), ('"0.7.0 n\'a pas change depuis la copie', '"l\'avion de depart n\'a pas change depuis la copie')])
