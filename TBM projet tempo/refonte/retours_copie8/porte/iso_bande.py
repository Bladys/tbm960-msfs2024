# lignes d'egale distance u (mm) a l'arete de l'appui, tracees sur les vraies photos calees : on lit directement ou passent les bords de la vraie bande
import sys, types; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
for n in ("bpy","mathutils","mathutils.bvhtree"): sys.modules.setdefault(n,types.ModuleType(n))
sys.modules["mathutils"].Matrix=sys.modules["mathutils"].Vector=object; sys.modules["mathutils.bvhtree"].BVHTree=object
import numpy as np, pieces6_porte as PO, peau as K; from PIL import Image, ImageDraw; IN=25.4; D="refonte/retours_copie8/porte/"
PO.vitre_poignee(); c=K.C("vitre_porte"); e=K.ebrasement("vitre_porte6",12.0,bord_mm=9.0,rangs=40,pas_mm=6,tendre=False); n=len(e.V)//41; G=e.V.reshape(41,n,3)
L=np.arange(1200.,1741.,10.); base=c.a(L); Pc=K.point(base); col=[]
for p in Pc: j=np.argmin(((G[0]-p)**2).sum(1)); g=G[:,j]; col.append((g,np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))]*IN))
print("largeur de l'appui (mm)",[(int(L[k]),round(float(col[k][1][-1]),1)) for k in range(0,len(L),6)])
def pt(u): return np.array([K.point(base[k:k+1]+c.normale(L[k:k+1])*(-u/IN))[0] if u<=0 else [np.interp(u,col[k][1],col[k][0][:,w]) for w in range(3)] for k in range(len(L))])
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def proj(w,P): q=(P-w[3:6])@rot(w[:3]).T; return np.c_[w[6]*q[:,0]/q[:,2]+w[7],w[6]*q[:,1]/q[:,2]+w[8]]
Im=[]
for w,ph,B,z in ((np.load(D+"cale3_0.npy"),"refonte/retours_copie8/photos/p14.jpg",(0,1210,640,1330),2.9),(np.load(D+"cale964_0.npy"),"refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg",(330,250,1000,620),2.8)):
    im=Image.open(ph).convert("RGB").crop(B); im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS); nu=im.copy(); d=ImageDraw.Draw(im)
    for u,cl in ((-6,(255,0,0)),(0,(255,140,0)),(10,(255,255,0)),(20,(0,220,0)),(30,(0,255,255)),(40,(60,120,255)),(50,(200,80,255)),(60,(255,255,255))):
        q=(proj(w,pt(u))-np.array(B[:2]))*z; d.line([tuple(x) for x in q],fill=cl,width=2)
    A,Z_=proj(w,pt(-6)),proj(w,pt(60))
    for k in range(0,len(L),5): a,b=(A[k]-B[:2])*z,(Z_[k]-B[:2])*z; d.line([tuple(a),tuple(b)],fill=(0,0,0),width=1); d.text(tuple(a+4),str(int(L[k])),fill=(0,0,0))
    Im+=[nu,im]
W=Image.new("RGB",(max(i.width for i in Im),sum(i.height for i in Im)+18)); y=0
for i in Im: W.paste(i,(0,y)); y+=i.height+6
W.save("refonte/retours_copie8/controle/iso_bande.jpg",quality=92); print(W.size)
