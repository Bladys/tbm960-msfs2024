# vue du pilote, par lancer de rayons sur grille grossiere : premiere matiere touchee par rayon
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
from PIL import Image
g=G(SRC+"TBM960_Fuselage/model/TBM960_FUSELAGE_LOD0.gltf")
E=np.array([11.4,25.2,-135.19])
W_,H_=240,136; fov=np.radians(75)
Z=np.full((H_*3,W_*3),1e9); C=np.zeros((H_*3,W_*3,3),np.uint8); W3,H3=W_*3,H_*3; f=W3/2/np.tan(fov/2)
coul={'TBM960_PARE_BRISE':None,'TBM960_HUBLOTS':None,'TBM960_GLACE_FEUX':None,'Registration_Number':None}
base={'TBM960_CABINE':(190,170,140),'TBM960_FUSELAGE_AV':(90,110,160),'TBM960_FUSELAGE_AR':(90,110,160),'TBM960_OUVRANTS':(150,150,170),'TBM960_EMPENNAGE':(90,110,160),'TBM960_ETIQUETTES':(220,60,60),'LIGHTS':(255,255,120)}
for i,n in enumerate(g.g['nodes']):
    if 'mesh' not in n: continue
    M=g.monde(i)
    for p in g.g['meshes'][n['mesh']]['primitives']:
        m=g.g['materials'][p['material']]
        if m['name'] in coul: continue
        P=g.acc(p['attributes']['POSITION']).astype(float); Q=(np.c_[P,np.ones(len(P))]@M.T)[:,:3]/IN-E
        I=g.acc(p['indices']).reshape(-1,3).astype(int); T=Q[I]
        nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(nn,axis=1); k=l>1e-9; T=T[k]; nn=nn[k]/l[k,None]
        if not m.get('doubleSided'): k=(nn*T[:,0]).sum(1)<0; T=T[k]; nn=nn[k]
        k=(T[:,:,2]>.5).all(1); T=T[k]; nn=nn[k]
        x=W3/2-T[:,:,0]/T[:,:,2]*f; y=H3/2-T[:,:,1]/T[:,:,2]*f
        k=(x.max(1)>=0)&(x.min(1)<W3)&(y.max(1)>=0)&(y.min(1)<H3); T,nn,x,y=T[k],nn[k],x[k],y[k]
        b=np.array(base.get(m['name'],(200,200,200)))
        for t,nv,X,Y in zip(T,nn,x,y):
            x0,x1=int(max(0,np.floor(X.min()))),int(min(W3-1,np.ceil(X.max()))); y0,y1=int(max(0,np.floor(Y.min()))),int(min(H3-1,np.ceil(Y.max())))
            if x1<x0 or y1<y0: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            d=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
            if abs(d)<1e-9: continue
            a=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/d; c=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/d; e=1-a-c
            ok=(a>=0)&(c>=0)&(e>=0)
            if not ok.any(): continue
            z=1/(a/t[0,2]+c/t[1,2]+e/t[2,2]); S=Z[y0:y1+1,x0:x1+1]; ok&=z<S
            S[ok]=z[ok]; lum=.35+.65*abs(nv@np.array([.3,.8,-.5])/.99); C[y0:y1+1,x0:x1+1][ok]=np.clip(b*lum,0,255).astype(np.uint8)
C[Z>1e8]=(200,225,255)
Image.fromarray(C).save(os.path.join(os.path.dirname(os.path.abspath(__file__)),"vue_pilote.png")); print("ciel %.0f%%"%(100*(Z>1e8).mean()),"plus proche",Z.min().round(1))
