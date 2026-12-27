# -*- coding: utf-8 -*-
"""Pose les sons FTSiM dans un dossier sound. pose.py source|integration <dossier sound> [faire]      sans « faire » : montre seulement.
source : sound.xml sans les blocs G3000 et commandes, que integre.py ajoute ensuite (refonte/avion/projet) ; integration : sound.xml complet.
Les wav du projet sont des liens physiques partagés : rien n'est ouvert en écriture, les anciens noms sont seulement retirés de ce dossier."""
import os, shutil, sys
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sortie"); quoi, d = sys.argv[1:3]; faire = "faire" in sys.argv[3:]; P = os.path.join(B, "pose_" + quoi); assert os.path.exists(d + "/sound.xml"), d
t = open(d + "/sound.xml", encoding="utf-8").read(); assert ("G3000 : debut" in t) == (quoi == "integration"), "ce dossier n'est pas de ce type : " + quoi
vieux = [l.strip() for l in open(P + "/A_RETIRER.txt", encoding="utf-8") if l.strip() and os.path.exists(os.path.join(d, l.strip()))]; neufs = sorted(os.listdir(B + "/wav")); print("retire", len(vieux), "wav ; pose", len(neufs), "wav et sound.xml dans", d, "" if faire else "(essai, rien d'écrit)")
if faire:
    for f in neufs: shutil.copyfile(B + "/wav/" + f, d + "/" + f + ".neuf"); os.replace(d + "/" + f + ".neuf", d + "/" + f)
    shutil.copyfile(P + "/sound.xml", d + "/sound.xml.neuf"); os.replace(d + "/sound.xml.neuf", d + "/sound.xml"); [os.remove(os.path.join(d, f)) for f in vieux]
