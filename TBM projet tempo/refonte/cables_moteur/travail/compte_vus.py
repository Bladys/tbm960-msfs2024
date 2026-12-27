"""compte_vus.py [autre.npz] : triangles exportes (vue != 0) et de source, par piece et par budget, d'apres faces_vues.npz ; une colonne par degre de vue"""
import sys, numpy as np, atelier as AT
z = np.load(sys.argv[1] if len(sys.argv) > 1 else AT.T + "refonte/essais/cables_moteur/faces_vues.npz", allow_pickle=True); N = {}
for i, n in enumerate(z["noms"]):
    v = z["v%d" % i]
    N[str(n)] = [int((v != 0).sum())] + [int((v == q).sum()) for q in (1, 2, 3, 0)]
if __name__ == "__main__":
    M = [m for m in AT.MIENNES + ["ANNEAU_FIXATION", "CONDUIT_ECHAPPEMENT", "JOINT_ENTREE_AV", "COLLIERS_DURITES", "SORTIES_SEPARATEUR"] if m in N]; M = sorted(set(M), key=lambda n: -N[n][0])
    print("piece                    exporte   bien  fente  prudence  jamais")
    for n in M: print("%-24s %6d  %6d %6d %6d %6d" % (n, *N[n]))
    G = dict(AT.BUDGET, M_GENERATEUR=("CARTER_GAZ INJECTEURS RAMPES_CARBURANT ALLUMEURS CLOISON_MOTEUR_1 CLOISON_MOTEUR_2 CLOISON_MOTEUR_3 ANNEAU_FIXATION VIS_ANNEAU", 12000), M_FAISCEAUX=("TUBES_HUILE TUBES_DROITE FAISCEAUX COLLIERS CONNECTEURS", 16000), COLLIERS=("COLLIERS_DURITES COLLIERS", 10500), M_OUVERTURES=("CONDUIT_ECHAPPEMENT TURBINE_PUISSANCE TUYERE_ADMISSION EQUIPEMENTS_PRISE CONDUIT_ADMISSION CONDUIT_BRIDES VOLETS_SEPARATEUR SORTIES_SEPARATEUR", 18000))
    for g, (l, m) in G.items(): k = sum(N.get(x, [0])[0] for x in l.split()); print("budget %-14s %6d / %6d  %s" % (g, k, m, "" if k <= m else "DEPASSE de %d" % (k - m)))
