# ou tombe chaque abscisse de vitre_droite dans l'image 05 (y en px de la planche c05) et dans l'avion
import sys, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import peau as K, pieces6_fente as PF
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def pr(w,X): c=(X-w[3:6])@rot(w[:3]).T; return np.stack([w[6]*c[:,0]/c[:,2]+w[7],w[6]*c[:,1]/c[:,2]+w[8]],1)
w=np.load("refonte/retours_copie8/porte/cale05_0.npy"); L=K.C("vitre_droite").longueur_mm; print("longueur",L); x=np.arange(1900,2360,20.); X=K.point(K.C("vitre_droite").a(x%L)); u=(pr(w,X)-(840,0))*1.6
for a,b,c in zip(x,X,u): print("x %d  y %.1f a %.1f  planche %.0f %.0f"%(a,b[1],b[2],*c))
