from tubes import *
import sys
quoi = sys.argv[1]
CAS = dict(sorti_detendu=dict(TRAIN_PRINCIPAL_G=0., AMORTISSEUR_PRINCIPAL_G=0.), sorti_pose=dict(TRAIN_PRINCIPAL_G=0., AMORTISSEUR_PRINCIPAL_G=1.667), rentre=dict(TRAIN_PRINCIPAL_G=6.6667, AMORTISSEUR_PRINCIPAL_G=0.))
L, n0 = charge_comp(["TRAIN_GAUCHE"], ["AILE_GAUCHE"], temps=dict(TRAIN_GAUCHE=CAS[quoi])); print(n0, len(L)); rapport(L, n0, "TRAIN GAUCHE " + quoi)
