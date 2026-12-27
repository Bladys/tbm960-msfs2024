import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail"]
from voir_pieces import planche
T="H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail/"
planche(T+"p_aile1.png",["TBM960_AILE_GAUCHE:0"],(70,-12,-160,48),vues=("dessus","dessous"),W=930,H=900,pas=10)
planche(T+"p_aile2.png",["TBM960_AILE_GAUCHE:0"],(212,0,-160,48),vues=("dessus","dessous"),W=930,H=900,pas=10)
planche(T+"p_capot.png",["TBM960_CAPOT:0"],(0,-4,-40,40),vues=("gauche","face","dessus"),W=640,H=640,pas=5)
planche(T+"p_moteur.png",["TBM960_CAPOT:0:CAPOT_PORTE_G=3.33,CAPOT_PORTE_D=3.33","TBM960_MOTEUR:0"],(0,0,-52,28),vues=("gauche","droite"),W=900,H=800,pas=5)
