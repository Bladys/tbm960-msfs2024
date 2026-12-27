# -*- coding: utf-8 -*-
"""etat.py : ou en est chaque zone (heures des fichiers livres, cartes 4K, derniere ligne du journal). Python de l'atelier, sans Blender."""
import glob, os, time
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); h = lambda f: time.strftime("%H:%M", time.localtime(os.path.getmtime(f))) if os.path.exists(f) else "--:--"
N = dict(coque="CKP_COQUE", planche_centre="CKP_PLANCHE_A", planche_cotes="CKP_PLANCHE_B", console="CKP_CONSOLE", volants="CKP_VOLANTS", plafond="CKP_PLAFOND", sieges="CKP_SIEGES")
for z, m in N.items():
    s = os.path.join(D, "zones", z, "sortie"); T = [os.path.join(s, "texture", "%s_%s.png" % (m, k)) for k in ("ALBD", "COMP", "NORM")]; taille = ""
    if os.path.exists(T[0]):
        b = open(T[0], "rb").read(24); taille = "%d" % int.from_bytes(b[16:20], "big")
    J = os.path.join(D, "zones", z, "JOURNAL.md"); l = [x.strip() for x in open(J, encoding="utf-8") if x.strip()][-1][:150] if os.path.exists(J) else ""
    print("%-15s bas %s haut %s cartes %s %s %s %-5s mouv %s grav %s LISEZMOI %s | %s" % (z, h(os.path.join(s, z + "_bas.blend")), h(os.path.join(s, z + "_haut.blend")), *[h(t) for t in T], taille, h(os.path.join(s, "mouvements.json")), h(os.path.join(s, "gravures.json")), h(os.path.join(s, "LISEZMOI.md")), l))
