import numpy as np; from PIL import Image; T="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/texture/"
z=np.load("casq_avant.npz"); C=z["T"].mean(1); U=z["U"].mean(1); f=z["fin"]; print(z["U"].min((0,1)),z["U"].max((0,1)))
for s in ("ALBD","COMP","NORM"):
    a=np.asarray(Image.open(T+"CKP_COQUE_%s.png"%s).convert("RGB")); p=(U*4096).astype(int)%4096; v=a[p[:,1],p[:,0]]; print(s)
    for nom,g in (("dessus centre",(f==0)&(abs(C[:,0])<14)&(C[:,2]>-116)),("dessous centre",(f==0)&(abs(C[:,0])<14)&(C[:,2]<-116)&(z["N"].mean(1)[:,1]<0)),("levre",(f==0)&(abs(C[:,0])<14)&(C[:,2]<-119)),("bout",(f==0)&(abs(C[:,0])>19)),("noir",f==1)): print("  ",nom,int(g.sum()),np.percentile(v[g],[5,50,95],axis=0).round().tolist())
