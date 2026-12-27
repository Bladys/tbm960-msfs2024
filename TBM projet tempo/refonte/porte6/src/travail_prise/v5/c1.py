import numpy as np,peau as K,pieces6_prise as PR
E=np.array([.32,.566,-3.62])/.0254
for x0 in (-120,-90,-50,0,60):
    x=np.array([PR.XC+x0]); P,W,M=PR._repere(PR._lit(x)); X=PR._u(PR._repere(PR._lit(x+1))[0]-P); p=PR._hermite(PR._lit(x),np.array([.6])); d=PR._u(p-E)[0]; print(x0,"rayon : x %.2f  w(vers la glace) %.2f  z(profondeur) %.2f"%(d@X[0],d@W[0],-d@M[0]), "distance %.0f mm"%(np.linalg.norm(p-E)*25.4))
