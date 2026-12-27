import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail"]
from voir_pieces import planche
T="H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail/"
planche(T+"p_stab.png",["TBM960_FUSELAGE:0"],(60,28,-375,42),seul=["FUSELAGE_MESH","QUEUE_"],vues=("dessus","arriere"),W=900,H=700,pas=10)
planche(T+"p_arriere.png",["TBM960_FUSELAGE:0"],(0,20,-385,24),seul=["FUSELAGE_MESH","QUEUE_"],vues=("gauche","dessus"),W=800,H=700,pas=5)
