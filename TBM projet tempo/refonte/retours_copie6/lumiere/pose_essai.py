# pose_essai.py <essai de depart> <essai d'arrivee> <dossier des lumieres du poste> [lettres] : cartes d'essai completes, poste et fuselage, avec la MEME reference
import sys, os; sys.path[:0]=["cockpit_d/socle","refonte/porte6/src"]; import ensemble as EN, ensemble_fus as EF; T="H:/TBM 980/TBM 960/TBM projet tempo/"; L=T+"refonte/retours_copie6/lumiere/"
a,b,e=sys.argv[1:4]; EN.SORT=L+e; S=L+"essai/"+b; os.makedirs(S,exist_ok=True); print("reference",round(EN.reference(),4)); M=dict(coque="CKP_COQUE",planche_centre="CKP_PLANCHE_A",planche_cotes="CKP_PLANCHE_B",console="CKP_CONSOLE",volants="CKP_VOLANTS",plafond="CKP_PLAFOND",sieges="CKP_SIEGES")
for z,m in M.items():
    v=T+"refonte/porte6/avant_montage/retours6_console/sorties/%s/texture/%s_COMP.png"%(z,m); s=v if os.path.exists(v) else T+"cockpit_d/zones/%s/sortie/texture/%s_COMP.png"%(z,m); EN.applique(s,z,S+"/"+m+"_COMP.png")
EF.applique(T+"refonte/porte6/montage/fus",L+(sys.argv[4] if len(sys.argv)>4 else "ens"),L+"essai/"+a,S,"CPG")
