# quelles pieces font le noir de notre joint, dans l'angle des photos
import os, sys; Q=int(os.environ["Q"]); sys.argv=["x","coind"]; src=open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf8").read().split('if v=="photo"')[0].replace("P,N,T=P[g],N[g],T[g]","P,N,T=P[g],N[g],T[g]; Og=Ob[g]").replace("C[y0:y1,x0:x1][k]=col[T[i]]*s[:,None]+sp[:,None]","C[y0:y1,x0:x1][k]=(Og[i]+1)/255").replace("(np.clip(C,0,1)**.8*255)","(C*255+.5)").replace("C=np.zeros((H,W,3))+.33","C=np.zeros((H,W,3))"); exec(src)
sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import peau as K
def pr(w,X): c=(X-w[3:6])@rot(w[:3]).T; return np.stack([w[6]*c[:,0]/c[:,2]+w[7],w[6]*c[:,1]/c[:,2]+w[8]],1)
cal,w0,h0=(("cale3_0",1171,2576),("cale964_0",1440,1362),("calefh_0",1449,2576))[Q]; w=np.load(D+cal+".npy"); c_=K.verre("vitre_porte"); L_=c_.longueur_mm if not callable(c_.longueur_mm) else c_.longueur_mm()
l=np.array([108.,204.,300.,396.,480.]); q=c_.a(l); n=c_.normale(l); u0,u1=pr(w,K.exterieur(q,12.)),pr(w,K.exterieur(q+n*(10/25.4),12.)); B=(max(int(u0[:,0].min())-80,0),max(int(u0[:,1].min())-80,0),min(int(u0[:,0].max())+80,w0),min(int(u0[:,1].max())+80,h0)); I=np.asarray(rend(rot(w[:3]),w[3:6],w[6],w[7],w[8],B,3.0,SS=1))[...,0]
for i in range(len(l)):
    o=None; s=""
    for m in np.arange(-32,14,.5):
        p=(u0[i]+(u1[i]-u0[i])/10*m-B[:2])*3; x,y=int(p[0]),int(p[1]); k=I[y,x] if 0<=y<I.shape[0] and 0<=x<I.shape[1] else -1
        if k!=o: s+=" | %.1f %s"%(m,"vide" if k==0 else ("hors" if k<0 else no[k-1])); o=k
    print(("p14","n964","fh")[Q],"l %.0f"%l[i],s)
