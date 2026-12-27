# Prepare source\ et source\fuselage\ a livrer : copie de avion/src sans les fichiers de travail, sans file d'attente ni chemins de cette machine.   python prepare_sources.py <src> <sortie> [atelier famille...]
import os, re, shutil, sys
S, D = sys.argv[1:3]
if os.path.isdir(D): shutil.rmtree(D)
SANS = {"CONTRAT.md", "voir_train.py", "voir_fus.py", "photos_fus.json", "file_attente.py", "essai_tole.py", "ajuster_raccord.py", "ajuster_verriere.py", "lisser_verriere.py"}
n = 0
for sous in ("", "fuselage", "collisions"):
    a, b = os.path.join(S, sous), os.path.join(D, sous); os.makedirs(b, exist_ok=True)
    for f in sorted(os.listdir(a)):
        p = os.path.join(a, f)
        if os.path.isdir(p) or f in SANS: continue
        if not f.endswith((".py", ".html", ".json")): shutil.copy2(p, b); n += 1; continue
        o = open(p, "rb").read(); t = o.decode("utf-8")
        t = re.sub(r"^import file_attente[^\r\n]*\r?\n", "", t, flags=re.M)
        t = t.replace("surface lisse ajustee par ajuster_verriere.py sur les points mesures (grille theta x a)", "surface lisse ajustee sur les points mesures des photos (grille theta x a, verriere.npz)").replace("(raccord.npz, ajuster_raccord.py)", "(raccord.npz)")
        for m in ("scratchpad", "Users/Rays", "Users\\Rays", "file_attente", "ajuster_verriere", "ajuster_raccord"): assert m not in t, (f, m)
        open(os.path.join(b, f), "wb").write(t.encode("utf-8")); shutil.copystat(p, os.path.join(b, f)); n += 1
# atelier commun aux familles de pieces ajoutees ensuite (groupe de parc, cales, ailes) : programmes seulement, sans fiches ni images de travail
if len(sys.argv) > 3:
    A = sys.argv[3]
    for sous in ["commun"] + sys.argv[4:]:
        a, b = os.path.join(A, sous), os.path.join(D, "atelier", sous); os.makedirs(b, exist_ok=True)
        for f in sorted(os.listdir(a)):
            p = os.path.join(a, f)
            if os.path.isdir(p) or f == "file_attente.py" or not f.endswith((".py", ".npy")): continue
            if f.endswith(".npy"): shutil.copy2(p, b); n += 1; continue
            t = open(p, "rb").read().decode("utf-8"); t = re.sub(r"^import file_attente[^\r\n]*\r?\n", "", t, flags=re.M).replace("import chemin, file_attente, famille", "import chemin, famille").replace("import chemin, famille as FA, file_attente", "import chemin, famille as FA")
            for m in ("scratchpad", "Users/Rays", "Users\\Rays", "file_attente", "422729026642"): assert m not in t, (f, m)
            open(os.path.join(b, f), "wb").write(t.encode("utf-8")); shutil.copystat(p, os.path.join(b, f)); n += 1
# version 0.6.0 : poste, livree Raystudio, reglage du vol et enregistreur, pris a cote du dossier de l'avion
if len(sys.argv) > 3:
    R = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); EXCLU = re.compile(r"(essai\w*|corrige_\w*|ajoute_\w*|refait_\w*|maj_\w*|tranche|coup_oeil|Essais_avant_\w*|Essais)\.(py|cs)$")
    for ou, nom, choix in (("poste/outils", "poste", r"\.py$"), ("livree_rs/outils", "livree_raystudio", r"\.(py|cs)$"), ("vol", "vol", r"\.py$"), ("vol/formules", "vol/formules", r"^table_officielle\.json$"),
                           ("vol/donnees", "vol/donnees", r"^donnees_vol\.(md|json)$"), ("vol/origine_060", "vol/origine_060", r"\.cfg$"), ("enregistreur", "enregistreur", r"\.(py|cs|sh|txt)$"), ("ecran/source", "ecran/source", r"\.(js|py)$"), ("ecran/essai", "ecran/essai", r"\.(js|html|py)$")):
        a, b = os.path.join(R, ou), os.path.join(D, nom)
        if not os.path.isdir(a): print("absent :", a); continue
        os.makedirs(b, exist_ok=True)
        for f in sorted(os.listdir(a)):
            p = os.path.join(a, f)
            if os.path.isdir(p) or not re.search(choix, f) or EXCLU.match(f): continue
            t = open(p, "rb").read().decode("utf-8")
            for m in ("scratchpad", "Users/Rays", "Users\\Rays", "422729026642"): assert m not in t, (f, m)
            shutil.copy2(p, b); n += 1
    q = os.path.join(R, "vol", "reglages_060.json")
    if os.path.exists(q): shutil.copy2(q, os.path.join(D, "vol")); n += 1
print(n, "fichiers dans", D)
