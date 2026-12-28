import sys,numpy as np; sys.path[:0]=["cockpit_d/socle"]; import repere as R; from PIL import Image, ImageDraw
X="refonte/retours_copie8/plafond/"; A=R.BombeAncienne(); d=np.load(X+"coque.npz"); V,T=d["V"],d["T"]; g=(abs(V[:,0])<14)&(V[:,1]>26)&(V[:,2]<-127)&(V[:,2]>-140); i=np.flatnonzero(g); q=np.full((len(V),3),np.nan); q[i]=[A.uv(V[k]) for k in i]; np.save(X+"coque_uv.npy",q); t=T[g[T].all(1)]
p=np.load(X+"panneau.npz"); qp=np.array([A.uv(x) for x in p["V"]]); np.save(X+"panneau_uv.npy",qp); im=Image.new("RGB",(1800,1500),"white"); D=ImageDraw.Draw(im)
def dessine(x0,x1,y0,y1,oy,L):
    k=1800/(x1-x0); f=lambda a:(float((a[0]-x0)*k),float(oy+(y1-a[1])*k))
    for Q,TT,c in L:
        for tr in TT:
            P=[f(Q[j]) for j in tr]
            if all(-900<a<2700 and oy<b<oy+(y1-y0)*k for a,b in P): D.polygon(P,outline=c(Q[tr])) 
col=lambda z: (200,30,30) if z[:,2].min()<-3 else (30,30,200) if z[:,2].max()>3 else (0,0,0)
dessine(-340,340,-70,130,0,[(q,t,col)]); dessine(-330,-170,-22,68,545,[(q,t,col),(qp,p["T"],lambda z:(0,150,0))]); im.save(X+"coque_uv.png"); print(len(i),"n",np.nanpercentile(q[:,2],[0,5,50,95,100]))
