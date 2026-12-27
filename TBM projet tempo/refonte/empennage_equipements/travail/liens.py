"""lie les images du projet commun dans le projet d'essai, puis detache celles que l'essai va ecrire (l'image commune n'est jamais touchee).  liens.py <texture commune> <texture d'essai> <0|1>"""
import os, sys, shutil
a, b, ecrit = sys.argv[1:]; S = ("TBM960_EMPENNAGE_", "TBM960_ETIQUETTES_", "TBM960_HUBLOTS_", "TBM960_IMMATRICULATION")
for f in os.listdir(a):
    d = os.path.join(b, f)
    if f.startswith(S) and ecrit == "1":
        if os.path.exists(d) and os.stat(d).st_nlink > 1: shutil.copy2(d, d + ".q"); os.replace(d + ".q", d)      # copie a la place du lien
        elif not os.path.exists(d): shutil.copy2(os.path.join(a, f), d)
    elif f.endswith((".png", ".xml")) and not os.path.exists(d):
        try: os.link(os.path.join(a, f), d)
        except OSError: shutil.copy2(os.path.join(a, f), d)
