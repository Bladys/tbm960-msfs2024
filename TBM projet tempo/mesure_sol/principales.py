import sys; sys.path.insert(0,'mesure_sol')
import numpy as np
from avion import noeud, trs
pr=np.load('mesure_sol/p2_princ.npy'); k=np.polyfit(pr[:,4],pr[:,3],1)
for t in (float(np.load('mesure_sol/p1_amort_g.npy')),1.3336):
    M=noeud('TBM960_TRAIN_GAUCHE','COULISSE_G',{'TRAIN_PRINCIPAL_G':0,'AMORTISSEUR_PRINCIPAL_G':t})@trs((0,-.1905,0)); o=M[:3,3]/.0254; Y=M[:3,1]; print('amortisseur %.4f s : origine des cales principales'%t,np.round(o,3),'; axe vertical incline de %.2f deg'%np.degrees(np.arccos(Y[1])),'; sol vu a la meme abscisse (prolonge de a -160 a %.0f) %.3f ; semelle - sol = %+.2f in'%(o[2],np.polyval(k,o[2]),o[1]-np.polyval(k,o[2])))
# contact physique attendu par le modele de vol : point (y en pieds) + enfoncement
print('contact physique : nez %.2f in (sol vu -54.47), principale gauche %.2f in (sol vu %.2f)'%(-4.917*12+4.70,-4.882*12+4.92,np.median(pr[:,3])))
