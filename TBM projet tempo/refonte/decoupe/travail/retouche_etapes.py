from retouche import *
f = Texte("decoupe.py", neuf=True)
if "def jeux():" not in f.t:
    f.t = f.t.rstrip("\n") + '''


_JEUX = []


def jeux():
    """table des planches du fuselage (src/fuselage/jeux_fus.py), chargee par son chemin : src/fuselage a des modules de meme nom que ceux de src."""
    if not _JEUX:
        import importlib.util, os
        s = importlib.util.spec_from_file_location("jeux_fus_table", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fuselage", "jeux_fus.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); _JEUX.append(m)
    return _JEUX[0]


PEAUX, PEINTES = "AFB", "AFBQD"                                                   # planches de la peau du fuselage ; planches peintes par les livrees


def matieres(lettres):
    """noms des matieres de ces planches, variantes a grain fin comprises"""
    J = jeux(); return tuple(J.JEUX[l]["mat"] + d for l in lettres if l in J.JEUX for d in [""] + ["_" + x for x in J.DETAILS])
'''
f.fin()

f = Texte("anneaux.py")
f.r('("TBM960_FUSELAGE", (1, 2), gouverne, gouverne, 1, (55.80, 66.00))', '("TBM960_EMPENNAGE", (1, 2), gouverne, gouverne, 1, (55.80, 66.00))')
f.fin()

f = Texte("films.py")
f.r('from gltf_np import Modele\n', 'from gltf_np import Modele\nimport decoupe as DC\n')
f.r('FILMS = [("TBM960_FUSELAGE_LOD2.gltf", "Registration_Number", ("TBM960_FUSELAGE_AV", "TBM960_FUSELAGE_AR"), .5), ("TBM960_FUSELAGE_LOD2.gltf", "Registration_Number_Derive", ("TBM960_EMPENNAGE",), .5)]      # modele, matiere du film, matieres de la tole, hauteur au moins (mm)',
    'FILMS = [("%s_LOD%d.gltf" % (m, q), film, DC.matieres(l), mini) for m, film, l in (("TBM960_FUSELAGE", "Registration_Number", DC.PEAUX), ("TBM960_EMPENNAGE", "Registration_Number_Derive", "Q")) for q, mini in ((1, .3), (2, .5), (3, 1.0))]      # modele, matiere du film, matieres de la tole, hauteur au moins (mm)')
f.fin()

f = Texte("etiquettes_loin.py")
f.r('"""Etiquettes exterieures du fuselage au niveau 1. L\'export ne les gardait qu\'au niveau 0 : elles disparaissaient d\'un coup a 7,7 m de l\'avion.\n', '"""Etiquettes exterieures du fuselage au niveau 1. L\'export ne les gardait qu\'au niveau 0 : elles disparaissaient d\'un coup a 7,7 m de l\'avion. Depuis la coupe en quatre modeles, l\'exporteur les pose lui-meme ; cette etape reste en filet.\n')
f.r('from films import hauteurs\n', 'from films import hauteurs\nimport decoupe as DC\n')
f.r('TOLES = ("TBM960_FUSELAGE_AV", "TBM960_FUSELAGE_AR", "TBM960_EMPENNAGE", "TBM960_OUVRANTS", "TBM960_SOUTE",', 'TOLES = DC.matieres(DC.PEINTES + "PT") + ("TBM960_SOUTE",')
f.r('''    if any(x["name"] == MATIERE for x in j["materials"]): return "deja presentes"
''', '''    if any(x["name"] == MATIERE for x in j["materials"]): return "deja presentes"
    if not any(x["name"] == MATIERE for x in j0["materials"]) or not choisies(m0): return "aucune qui se voie de dehors"
''')
i = f.t.index("def tout(dossier):"); j = f.t.index('if __name__ == "__main__"')
f.t = f.t[:i] + '''def tout(dossier):
    R = []
    for m in DC.MODELES:
        f = [os.path.join(dossier, "%s_LOD%d.gltf" % (m, q)) for q in (0, 1)]
        if all(map(os.path.exists, f)): R.append("etiquettes de %s au niveau 1 : %s" % (m, ajoute(*f)))
    return "\\n".join(R) or "etiquettes : pas de fuselage"


''' + f.t[j:]
f.fin()

f = Texte("baie_issue.py")
f.r('noms[r[0]] == "TBM960_FUSELAGE"', 'noms[r[0]] == "TBM960_PORTES"'); f.r('"TBM960_FUSELAGE_LOD[0-9].gltf"', '"TBM960_PORTES_LOD[0-9].gltf"'); f.fin()

f = Texte("paquet.py")
f.r('plein_format, champ_peaux, baie_issue\n', 'plein_format, champ_peaux, baie_issue, seuils, decoupe\n')
f.r('if os.path.exists(os.path.join(PROJET, "model", "TBM960_FUSELAGE.xml")): MODULES["TBM960_Fuselage"] = "TBM960_FUSELAGE"      # etape suivante : l\'avion sans ses ailes\n',
    'for x in decoupe.MODELES:                                                         # fuselage, empennage, portes, cabine : quatre modules de meme origine (src/decoupe.py)\n    if os.path.exists(os.path.join(PROJET, "model", x + ".xml")): MODULES[decoupe.DOSSIER[x]] = x\n')
f.r('TBM960_Poste="TBM960_Fuselage")      # modules sans textures a eux : leur texture\\\\texture.cfg renvoie au dossier de l\'aile gauche', 'TBM960_Poste="TBM960_Fuselage", **{decoupe.DOSSIER[m]: "TBM960_Fuselage" for m in decoupe.MODELES[1:]})      # modules sans textures a eux : leur texture\\\\texture.cfg renvoie au dossier de l\'aile gauche ou du fuselage')
f.r('QUALITE = tuple("TBM960_%s_ALBD.png.xml" % n for n in ("CAPOT", "FUSELAGE_AV", "FUSELAGE_AR", "EMPENNAGE", "OUVRANTS", "AILE", "VOILURE", "CONE"))', 'QUALITE = tuple(n + "_ALBD.png.xml" for n in ["TBM960_CAPOT", "TBM960_AILE", "TBM960_VOILURE", "TBM960_CONE"] + [decoupe.jeux().JEUX[l]["mat"] for l in decoupe.PEINTES if l in decoupe.jeux().JEUX])')
f.r('    print(modeles_jeu.tout(PROJET))\n', '    for l in seuils.tout(os.path.join(PROJET, "model")): print(l)                 # en dernier : les etapes ci-dessus ajoutent quelques sommets\n    print(modeles_jeu.tout(PROJET))\n')
f.fin()

# panneaux d'immatriculation : la matiere citee doit exister dans le modele du meme module, aux niveaux ou les lettres se lisent ; sinon les lettres disparaissent sans un mot
f = Texte("paquet.py", neuf=True)
if "VPainting" not in f.t:
    f.r('''    # textures de secours des livrees
''', '''    vus_ = {}
    for n in [n for n in C if n.endswith("panel.cfg")]:                           # textes peints (immatriculation) : numero unique dans tout l'avion, matiere presente dans le modele du module
        for s, k, v in C[n]:
            if s.startswith("VPAINTING") and k.lower() == "texture":
                dit(s not in vus_, "%s [%s] : numero unique dans l'avion %s" % (n, s, vus_.get(s, ""))); vus_[s] = n; m = n.split("/")[2] if n.startswith("attachments/") else None
                if m: L_ = [g for x_ in modeles(m) for g in lods(x_)[:4]]; M_ = [g for g in L_ if v not in {q["name"] for q in json.load(open(os.path.join(PROJET, "model", g), encoding="utf-8")).get("materials", [])}]; dit(not M_, "%s [%s] : matiere %s dans les %d premiers niveaux %s" % (m, s, v, len(L_), M_ or ""))
    # textures de secours des livrees
''')
    f.fin()

f = Texte("verifier_accord_textures.py")
f.r('"FUSELAGE", "AILE_GAUCHE"', '"FUSELAGE", "EMPENNAGE", "PORTES", "CABINE", "AILE_GAUCHE"'); f.fin()
