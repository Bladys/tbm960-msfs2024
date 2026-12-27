import avion as A
L = A.complet(modules=("TBM960_AILE_DROITE", "TBM960_TRAIN_DROIT"), garde=A.dehors)
for g in L.groupes[:60]: print(g["module"][7:], g["noeud"], g["mat"], g["alb"], g["comp"])
