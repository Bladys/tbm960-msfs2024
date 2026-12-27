import sys,numpy as np; sys.argv=["x"]; import maille as M
z=np.load("maille.npz"); print([k for k in z.files if not k.startswith("D")])
for c,k in((1,"G"),(-1,"D")):
    W=M.mur(c); V=z[k+"_V"]; F=z[k+"_F"]; no=z[k+"_noir"]
    P=V[F[no]]; q=np.concatenate([P,P.mean(1)[:,None],(P+np.roll(P,1,1))/2],1); n=len(q); d=M.signee(q.reshape(-1,3),W)[0].reshape(n,-1); A=z[k+"_A"][F[no]].mean(1)
    # distance du bord cuir correspondant : tout point noir plus loin de la paroi que 4 mm est suspect ; triangles tres allonges
    e=np.linalg.norm(P-np.roll(P,1,1),axis=2).max(1)*25.4; o=np.argsort(-e)[:6]; print(k,"noirs les plus longs",[(round(float(e[i]),1),A[i].round(1).tolist(),P[i].mean(0).round(2).tolist()) for i in o])
    print("  d noir min max",d.min().round(1),d.max().round(1))
T=z["N_T"]*1.0; 
e=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1)*25.4; g=(T[:,:,0].mean(1)>19.3); W=M.mur(1); 
from collections import Counter
P=T[g]; bb=P.reshape(-1,3); print("noirs caches pres du bout",g.sum(),bb.min(0).round(2),bb.max(0).round(2))
# points des noirs caches qui sortent de l'ombre du cuir : en avant de la paroi et au-dela du nez
d,_=M.signee(bb,W); s=(d>0.2)&(bb[:,1]>18.4)&(bb[:,2]<-117.3); print("devant la paroi vers le nez", bb[s].round(2).tolist()[:12], d[s].round(1).tolist()[:12])
