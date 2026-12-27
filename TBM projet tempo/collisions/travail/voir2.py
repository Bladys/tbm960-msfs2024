import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail"]
from voir_pieces import planche
T="H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail/"
planche(T+"p_groupe.png",["TBM960_GROUPE_PARC:0:GPU_APPROCHE=0"],(150,-23,-58,50),seul=["CHARIOT_MESH","PORTE_MESH","ROUE","CHARIOT_VITRES"],vues=("gauche","face","dessus"),pas=10)
planche(T+"p_helice.png",["TBM960_HELICE:0:PROPELLER_PITCH=0.13"],(0,0,8,48),seul=["CONE_HELICE","PROP_DETAIL_MESH"],vues=("gauche","face","dessus"),pas=10)
planche(T+"p_escalier.png",["TBM960_FUSELAGE:0:PORTE_CABINE=6.67"],(38,-10,-215,42),vues=("gauche","face","dessus"),pas=10)
planche(T+"p_queue.png",["TBM960_FUSELAGE:0"],(0,40,-340,70),vues=("gauche","arriere","dessus"),pas=20)
