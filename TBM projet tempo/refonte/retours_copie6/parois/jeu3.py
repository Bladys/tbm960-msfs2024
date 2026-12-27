import sys,numpy as np; ICI="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/parois"; exec(open(ICI+"/jeu.py",encoding="utf-8").read().split("P=semis(C[g])")[0])
g&=(C[:,:,2].min(1)<-108)&(C[:,:,2].max(1)>-121)&(np.abs(C[:,:,0]).max(1)>19); F=z["F"]; print("classes",np.bincount(F[g]))
from PIL import Image
for c,x in ((1,"pare_brise_g"),(-1,"pare_brise_d")):
    e=K.ebrasement(x,14.5,bord_mm=8.0,rangs=7,pas_mm=20); m1=len(e.V)//8; E=e.V.reshape(8,m1,3); s=[i for i in range(m1) if -119.5<E[7,i,2]<-111.2 and abs(E[0,i,0])>19]; s=s if c>0 else s[::-1]; E=E[:,s]
    u=np.linspace(0,len(s)-1,(len(s)-1)*20+1); w=np.linspace(0,7,141); i=np.minimum(u.astype(int),len(s)-2); f=(u-i)[None,:,None]; G=E[:,i]*(1-f)+E[:,i+1]*f; j=np.minimum(w.astype(int),6); h=(w-j)[:,None,None]; G=G[j]*(1-h)+G[j+1]*h; L=[]
    for k in np.unique(F[g]):
        t=cKDTree(semis(C[g&(F==k)],.006)); d=t.query(G)[0]*25.4; L.append(d); print(x,"classe",k,"mini par rang",[(round(q/20,1),round(float(d[q].min()),2),round(float(G[q,d[q].argmin(),2]),1)) for q in range(0,141,10)])
    d=np.min(L,0); im=np.stack([np.clip(L[0]/3,0,1),np.clip(d/1.0,0,1),np.clip(d/10,0,1)],-1); Image.fromarray((np.kron(im,np.ones((4,4,1)))*255).astype(np.uint8)).save(ICI+"/v/jeu3_%s.png"%x[-1])
