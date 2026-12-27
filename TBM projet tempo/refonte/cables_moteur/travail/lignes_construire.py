"""lignes_construire.py <base construire_moteur.py> <sortie> : retire les pieces de l'avant du moteur que personne ne voit ; s'arrete si une ligne n'est pas la, exactement une fois."""
import sys, py_compile, os
B, S = sys.argv[1:3]; t = open(B, encoding="utf-8").read(); n0 = t.count("\n")
OTE = ["NEZ_REDUCTEUR", "BOULONS_BRIDE_A", "COUVERCLES_LATERAUX", "BRIDES_REDUCTEUR", "BRIDE_ARRIERE", "CAPTEURS_BETA", "CAPTEUR_COUPLE", "BALAIS_DEGIVRAGE", "DETECTEUR_LIMAILLE", "FERRURES_CONDUIT", "PRISE_P3", "ENTREE_AIR"]
L = t.split("\n")
for o in OTE:
    k = [i for i, l in enumerate(L) if l.startswith("pose(P.") and '"%s"' % o in l]
    assert len(k) == 1, (o, k); del L[k[0]]
t = "\n".join(L)
for a, b in (('poses(P.joints_bleus(), (("JOINT_ENTREE_AV", "Joint silicone avant de l\'entrée d\'air"), ("JOINT_ENTREE_AR", "Joint silicone arrière de l\'entrée d\'air")), M, "[P]", z(55))',
              'pose(P.joint_bleu(), "JOINT_ENTREE_AV", M, "Joint silicone avant de l\'entrée d\'air", "[P]", z(55))'),
             ('pose(P.carter_reducteur(), "CARTER_REDUCTEUR", M, "Carter du réducteur planétaire à deux étages (1 : 15,5 environ)", "[O] [P]", z(18))',
              'pose(P.carter_reducteur(), "CARTER_REDUCTEUR", M, "Carter du réducteur planétaire à deux étages (1 : 15,5 environ), silhouette : personne ne le voit", "[O] [P]", z(18))'),
             ('pose(P.tubes_droite(), "TUBES_DROITE", M, "Drains et pressurisation des joints, côté droit", "[P]", (-16, 0, -44))',
              'pose(P.tubes_droite(), "TUBES_DROITE", M, "Drains, pression P3 et pressurisation des joints, côté droit", "[P]", (-16, 0, -44))')):
    assert t.count(a) == 1, a[:60]; t = t.replace(a, b)
open(S + ".tmp", "w", encoding="utf-8", newline="\n").write(t); py_compile.compile(S + ".tmp", cfile=S + ".tmpc", doraise=True); os.remove(S + ".tmpc"); os.replace(S + ".tmp", S); print("construire_moteur.py : %d lignes retirees" % (n0 - t.count("\n")))
