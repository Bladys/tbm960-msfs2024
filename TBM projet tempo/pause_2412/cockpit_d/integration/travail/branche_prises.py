# -*- coding: utf-8 -*-
"""branche_prises.py : PAS ENCORE LANCE (pause du 24/12 a 23 h 40). Branche outils/prises.py dans la chaine : integre.py, outils/prises.py, outils/croquis.py. A lancer une seule fois, a la reprise ; chaque remplacement est verifie (texte trouve une seule fois), rien n'est ecrit si un seul manque.
Reste a faire a la main ensuite : appeler prises.verifie(DST/model) dans controle.py (poste()), et ecarter la matiere CKP_PRISE dans outils/tablette.py et outils/restes.py (paves invisibles)."""
import os
B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/"
PLAN = {
"outils/prises.py": [('''def cites(xml):''', '''def tout(source, sortie, nom="TBM960_COCKPIT"):
    """pose les prises dans une copie des modeles de <source>. Un fichier dont le contenu n'a pas change garde sa date. Rend {niveau: noms poses}."""
    import filecmp
    L = lit(); os.makedirs(sortie + "/neuf", exist_ok=True); R = {}
    for f in sorted(glob.glob(source + "/%s_LOD*.gltf" % nom)):
        b = os.path.basename(f)[:-5]
        for x in (".gltf", ".bin"):
            if os.path.exists(sortie + "/neuf/" + b + x): os.remove(sortie + "/neuf/" + b + x)
        R[int(b[-1])] = pose(f, sortie + "/neuf/" + b + ".gltf", L)
        for x in (".gltf", ".bin"):
            a, c = sortie + "/neuf/" + b + x, sortie + "/" + b + x
            if os.path.exists(c) and filecmp.cmp(a, c, False): os.remove(a)
            else: os.replace(a, c)
    return R


def noeuds(N):
    """entrees a ajouter a noeuds.json pour que genere.py connaisse les prises : sans elles, il garde l'ancienne zone de clic"""
    return {e["nom"]: dict(parent=e["parent"], triangles=12, taille_mm=round(float(np.linalg.norm(e["taille"])) * 1000, 1), matieres=[MATIERE["name"]], objets=[], pivot_m=N[e["parent"]]["pivot_m"]) for e in lit() if e["parent"] in N}


def verifie(dossier, nom="TBM960_COCKPIT"):
    """controle des modeles poses : chaque prise a tous les niveaux ou son parent existe, sous ce parent, pave de 12 triangles a la bonne place, matiere invisible, identifiant. Rend (nombre au niveau 0, fautes)."""
    import gltf_ecrit
    L = lit(); F = []; n0 = 0
    for f in sorted(glob.glob(dossier + "/%s_LOD*.gltf" % nom)):
        d = gltf_ecrit.Doc(f); j = d.j; q = int(f[-6]); I = {n["name"]: n for n in j["nodes"]}; par = {j["nodes"][c]["name"]: n["name"] for n in j["nodes"] for c in n.get("children", [])}
        for e in L:
            if e["parent"] not in I: F += ["niveau 0 : parent %s absent" % e["parent"]] * (q == 0); continue
            n = I.get(e["nom"])
            if n is None: F.append("niveau %d : %s manque" % (q, e["nom"])); continue
            n0 += q == 0; p = j["meshes"][n["mesh"]]["primitives"]; A = j["accessors"][p[0]["attributes"]["POSITION"]]; X = np.asarray(d.D[p[0]["attributes"]["POSITION"]], float); m = j["materials"][p[0]["material"]]
            if par.get(e["nom"]) != e["parent"] or len(p) != 1 or len(d.D[p[0]["indices"]]) != 36 or n.get("extensions", {}).get("ASOBO_unique_id", {}).get("id") != e["nom"] or not m.get("extensions", {}).get("ASOBO_material_invisible", {}).get("enabled") or "ASOBO_tags" in m["extensions"] or np.abs((X.min(0) + X.max(0)) / 2 - e["centre"]).max() > 1e-5 or np.abs(X.max(0) - X.min(0) - e["taille"]).max() > 1e-5 or np.abs(np.array(A["min"]) - X.min(0)).max() > 1e-6: F.append("niveau %d : %s mal pose" % (q, e["nom"]))
    return n0, F


def cites(xml):''')],
"integre.py": [('''SONS_DES_COMMANDES = True''', '''PRISES = True              # False : sans les zones de clic a part (comportements/prises.json)
SONS_DES_COMMANDES = True'''),
('''    N = json.load(open(JEU + "/noeuds.json", encoding="utf-8")); prov = json.load(open(JEU + "/provisoire.json", encoding="utf-8")); n = 0
''', '''    N = json.load(open(JEU + "/noeuds.json", encoding="utf-8")); prov = json.load(open(JEU + "/provisoire.json", encoding="utf-8")); n = 0; import prises; ou = JEU + "/model/"
    if PRISES and prises.lit(): R = prises.tout(JEU + "/model", ICI + "/travail/prises"); ou = ICI + "/travail/prises/"; orphelines = sorted({e["parent"] for e in prises.lit()} - set(N)); N.update(prises.noeuds(N)); dit("zones de clic a part : %s par niveau" % ", ".join(str(len(v)) for q, v in sorted(R.items()))); None if not orphelines else alerte("prises.json cite des noeuds absents de l'export : " + ", ".join(orphelines))
'''),
('''        for x in (os.path.basename(f), b): copie(JEU + "/model/" + x, "model/" + x); lie(DST + "/model/" + x, MOD + "/model/" + x)''', '''        for x in (os.path.basename(f), b): copie(ou + x, "model/" + x); lie(DST + "/model/" + x, MOD + "/model/" + x)'''),
('''import genere; J = genere.Jeu(JEU); accorde(J);''', '''import genere; J = genere.Jeu(JEU); J.noeuds.update({k: v for k, v in N.items() if k not in J.noeuds}); accorde(J);''')],
"outils/croquis.py": [('"TBM960_ZONE_DE_CLIC") or', '"TBM960_ZONE_DE_CLIC", "CKP_PRISE") or')]}
S = {}
for f, L in PLAN.items():
    t = open(B + f, encoding="utf-8").read()
    for a, b in L: assert t.count(a) == 1, (f, a[:80], t.count(a)); t = t.replace(a, b)
    compile(t, B + f, "exec"); S[f] = t
for f, t in S.items(): open(B + f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(B + f + ".neuf", B + f); print("fait :", f)
