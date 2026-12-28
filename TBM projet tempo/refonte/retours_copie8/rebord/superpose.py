import sys, types; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
for n in ("bpy","mathutils","mathutils.bvhtree"): sys.modules.setdefault(n,types.ModuleType(n))
sys.modules["mathutils"].Matrix=sys.modules["mathutils"].Vector=object; sys.modules["mathutils.bvhtree"].BVHTree=object
import numpy as np, pieces6_porte as PO, peau as K; from PIL import Image, ImageDraw, ImageOps; IN=25.4; D="refonte/retours_copie8/porte/"
PO.vitre_poignee(); c0=K.C("vitre_porte"); c=K.C("vitre_porte6"); v=K.verre("vitre_porte")
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def proj(w,P): q=(P-w[3:6])@rot(w[:3]).T; return np.c_[w[6]*q[:,0]/q[:,2]+w[7],w[6]*q[:,1]/q[:,2]+w[8]]
l=np.linspace(0,v.longueur_mm,600); Vv=K.exterieur(v.a(l),12.0); l6=np.linspace(0,c.longueur_mm,600); P6=K.point(c.a(l6)); a=np.linspace(-145,-113.6,80); Ce=np.array([K.point(K.flanc(np.array([K._y_ceinture(np.array([x]))[0]]),np.array([x]),1))[0] for x in a])
Pp=K.point(K.C("porte_pilote").a(np.linspace(0,K.C("porte_pilote").longueur_mm,600)))
fe=np.load(D+"fente_g.npz") if 0 else None
Im=[]
for w,ph,B,z in ((np.load(D+"cale3_0.npy"),"refonte/retours_copie8/photos/p14.jpg",(0,1000,800,1520),2.4),(np.load(D+"cale964_0.npy"),"refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg",(300,60,1300,720),1.9)):
    im=ImageOps.autocontrast(Image.open(ph).convert("L").crop(B),cutoff=1).convert("RGB"); im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS); d=ImageDraw.Draw(im); g=lambda P:[tuple(x) for x in (proj(w,P)-np.array(B[:2]))*z]
    for P,cl in ((Vv,(255,0,0)),(P6,(255,150,0)),(Ce,(0,200,0)),(Pp,(0,120,255))): d.line(g(P),fill=cl,width=2)
    for s in range(1200,1741,50): x=g(K.point(c0.a(np.array([float(s)]))))[0]; d.text(x,str(s),fill=(255,0,255))
    Im.append(im)
W=Image.new("RGB",(max(i.width for i in Im),sum(i.height for i in Im)+6)); y=0
for i in Im: W.paste(i,(0,y)); y+=i.height+6
W.save("refonte/retours_copie8/rebord/superpose.jpg",quality=90); print(W.size, [np.round(np.load(D+f),2).tolist() for f in ("cale3_0.npy","cale964_0.npy")])
