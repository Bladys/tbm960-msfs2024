import os,re
f="controle.py"; t=open(f,encoding="utf-8").read()
def r(a,b):
    global t; assert t.count(a)==1,(t.count(a),a[:90]); t=t.replace(a,b)
r('''("|attachments/Rays/\\\\w+/effects/", "|attachments/Rays/TBM960_Cockpit/sound/[\\\\w.]+|attachments/Rays/\\\\w+/effects/", 1),''','''("|attachments/Rays/\\\\w+/effects/", "|attachments/Rays/TBM960_Cockpit/sound/[\\\\w.]+|common/effects/", 1),   # un .fx reste dans un module : fichier inattendu, echec
        ('os.path.join(RACINE, "attachments", SOCIETE, m, "effects", d["EffectFile"] + ".fx")', 'os.path.join(RACINE, "common", "effects", d["EffectFile"] + ".fx")', 1),''')
r('''print("\\n== Lampes"); import lampes; n, F = lampes.verifie(R); dit(not F, "%d lampes : noeud a tous les niveaux, effet present, circuit du bon type et du bon numero %s" % (n, F[:6] or ""))''','''effets_et_lampes()''')
r('''def originaux():
''','''def effets_et_lampes():
    """les .fx : six sections, dans common/effects seulement ; chaque EffectFile trouve son fichier ; le groupe de copie les emporte aussi dans effects/ a la racine du paquet"""
    import lampes; print("\\n== Lampes"); n, F = lampes.verifie(R); dit(not F, "%d lampes : noeud a tous les niveaux, effet present, circuit du bon type et du bon numero %s" % (n, F[:6] or "")); k, F = lampes.verifie_effets(R); dit(k and not F, "%d effets : six sections, valeurs presentes, tous dans common/effects %s" % (k, F[:8] or ""))
    c = {os.path.basename(p): open(p, "rb").read() for p in glob.glob(R + "/common/effects/*.fx")}; e = {os.path.basename(p): open(p, "rb").read() for p in glob.glob(P + "/paquet/PackageSources/Copys/*/Effets/*")}; d = lit(glob.glob(P + "/paquet/PackageDefinitions/*.xml")[0]); g = re.findall(r"<AssetDir>([^<]*\\\\\\\\Effets\\\\\\\\)</AssetDir>\\s*<OutputDir>effects\\\\\\\\</OutputDir>", d); dit(c == e and len(g) == 1, "les memes %d effets partent aussi dans effects/ a la racine du paquet" % len(e))
    cites = {x for p in glob.glob(R + "/attachments/Rays/*/config/systems.cfg") for x in re.findall(r"#EffectFile:(\\S+)", lit(p)) if not x.startswith("LIGHT_ASOBO_")}; seuls = {x[:-3] for x in c} - cites; dit(not seuls, "aucun effet orphelin %s" % (sorted(seuls) or ""))
    h = lit(R + "/attachments/Rays/TBM960_Helice/model/TBM960_HELICE.xml"); dit("if{ 1500 }" in h and "if{ 95 } els{ 12 } }" in h, "ITT apres l'arret : refroidissement lent en place")


def originaux():
''')
open(f+".neuf","w",encoding="utf-8",newline="\n").write(t); os.replace(f+".neuf",f)
