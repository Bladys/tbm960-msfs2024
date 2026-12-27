# pose7.py <essai> [lissage] : toutes les cartes de l'interieur avec les facteurs neufs (poste de reprise/poste, fuselage de reprise/ens, raccord compris) ; contacts des formes de la copie 6
import sys, os; sys.path[:0]=["cockpit_d/socle","refonte/porte6/src"]; import ensemble as EN, ensemble_fus as EF; T="H:/TBM 980/TBM 960/TBM projet tempo/"; L=T+"refonte/retours_copie6/lumiere/"; EN.SORT=L+"reprise/poste"; S=L+"essai/"+sys.argv[1]; os.makedirs(S,exist_ok=True)
if len(sys.argv)>2: EN.LISSAGE=float(sys.argv[2])
A=T+"refonte/porte6/avant_montage/"; M=dict(coque="CKP_COQUE",planche_centre="CKP_PLANCHE_A",planche_cotes="CKP_PLANCHE_B",console="CKP_CONSOLE",volants="CKP_VOLANTS",plafond="CKP_PLAFOND",sieges="CKP_SIEGES")
for z,m in M.items():
    c=[A+"retours6_casquette/texture/%s_COMP.png"%m if z=="coque" else "",A+"retours6_console/sorties/%s/texture/%s_COMP.png"%(z,m),T+"cockpit_d/zones/%s/sortie/texture/%s_COMP.png"%(z,m)]; EN.applique(next(f for f in c if f and os.path.exists(f)),z,S+"/"+m+"_COMP.png")
EF.applique(T+"refonte/porte6/montage/fus",L+"reprise/ens",L+"essai/soir2",S,"CPG")
