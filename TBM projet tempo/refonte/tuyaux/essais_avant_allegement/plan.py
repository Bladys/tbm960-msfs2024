# plan.py <dossier> <etapes> [vues vgd] [passes] : ecrit etapes.json pour suite.py
import sys, json, os
R = os.environ["R"]; J = os.environ["J"]; S = os.environ["S"]; PY = os.environ["PY"]; d, et = sys.argv[1:3]; vues = sys.argv[3] if len(sys.argv) > 3 else "vgd"; N = sys.argv[4] if len(sys.argv) > 4 else "24"
B = R + "/tuyaux/banc/avion/src"; SRC = S if "commun" in sys.argv else B; E = R + "/essais/tuyaux"; D = E + "/" + d; os.makedirs(D, exist_ok=True); O = R + "/tuyaux/essais/"; noms = open(O + "noms.txt").read().strip(); L = []
F = "tubes_prelevement,colliers_prelevement,vannes_prelevement,ferrures_vertes,caisson,durites,plenum,radiateur_huile,climatisation_droite,degivrage_levre,conduit_admission,sorties_separateur,equipements_prise,tuyere"
T = E + "/projet/texture"; ctx = ["contexte=" + J + "/TBM960_MOTEUR.blend", "remplace=" + noms]
if "G" in et: L.append(["refait_banc", "cmd", PY, "-X", "utf8", "-B", O + "refait_banc.py", S, B])
if "F" in et: L.append(["forme", R + "/tuyaux/banc/outils/forme_moteur.py", D + "/forme.blend", "fonction=" + F])
if "c" in et: L.append(["construit", SRC + "/construire_moteur.py", E])
if "i" in et: L.append(["installe", "cmd", PY, "-X", "utf8", "-B", O + "installe.py", S, B])
if "k" in et: L.append(["controle", O + "controle.py", J + "/TBM960_MOTEUR.blend", D + "/forme.blend", O + "noms.txt", O + "bouts.json", D + "/controle.json", "collisions=1"])
if "u" in et: L.append(["cuit", SRC + "/cuire_moteur.py", E, "N"])
if "p" in et: L += [["peint_" + l, "cmd", PY, "-X", "utf8", "-B", SRC + "/peindre_moteur.py", E, T, l] for l in "NW"]
if "f" in et: L.append(["finit", SRC + "/finaliser_moteur.py", E, E + "/projet"])
if "r" in et:
    b = E + "/projet/TBM960_MOTEUR.blend" if "forme" not in sys.argv else D + "/forme.blend"; rg = O + "regarde_v.py"
    if "v" in vues: L.append(["vues_v", rg, b, D + "/x.png"] + ctx + ["video=854,865d,865g,873,874,876,877,906", "etat=capot_g:1", "passes=" + N, "large_photo=1500"])
    if "g" in vues: L.append(["vues_g", rg, b, D + "/p_croix.png"] + ctx + ["etat=capot_g:1", "passes=" + N, "taille=1400x1000", "centre=18.9,2.5,-53.8", "dir=1,.25,.35", "large=12", "vue1=%s/p_coude.png;19.9,-6.2,-52.0;1,.35,.25;12" % D, "vue2=%s/p_batterie.png;22.7,-1.0,-62.0;1,.3,.35;13" % D, "vue3=%s/p_gaine.png;14.2,6.8,-52.6;1,.45,.05;12" % D, "vue4=%s/p_dessus.png;13,0,-54;.62,1,.0;52" % D, "vue5=%s/p_rotules.png;17.2,2.4,-39.5;1,.2,.35;13" % D])
    if "d" in vues: L.append(["vues_d", rg, b, D + "/p_droite.png"] + ctx + ["etat=capot_d:1", "passes=" + N, "taille=1500x950", "centre=-13,-1,-54", "dir=-1,.35,.05", "large=58", "vue1=%s/p_droite_bas.png;-14,-9,-62;-1,.5,.1;26" % D])
json.dump(L, open(D + "/etapes.json", "w", encoding="utf-8"), indent=1); print(D + "/etapes.json", [q[0] for q in L])
