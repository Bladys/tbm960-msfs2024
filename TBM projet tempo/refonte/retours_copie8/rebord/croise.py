# croise les deux photos calees : pour chaque abscisse a, le point (x, y) du pli vu a la fois sur p14 et sur N964BL
import sys, types; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
for n in ("bpy","mathutils","mathutils.bvhtree"): sys.modules.setdefault(n,types.ModuleType(n))
sys.modules["mathutils"].Matrix=sys.modules["mathutils"].Vector=object; sys.modules["mathutils.bvhtree"].BVHTree=object
import numpy as np, pieces6_porte as PO, peau as K; from scipy.optimize import least_squares; IN=25.4; D="refonte/retours_copie8/porte/"; np.set_printoptions(precision=2,suppress=True,linewidth=200)
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def proj(w,P): q=(np.atleast_2d(P)-w[3:6])@rot(w[:3]).T; return np.c_[w[6]*q[:,0]/q[:,2]+w[7],w[6]*q[:,1]/q[:,2]+w[8]]
w1,w2=np.load(D+"cale3_0.npy"),np.load(D+"cale964_0.npy")
C14=dict(S=[(10,1236),(100,1240),(200,1246),(300,1251),(400,1256),(500,1261)],F1=[(40,1258),(100,1259),(200,1261),(300,1264),(340,1266),(400,1270),(500,1273),(560,1275)],F2=[(0,1306),(100,1304),(200,1303),(300,1302),(400,1300),(500,1299),(600,1298)],PL=[(355,1291),(450,1291),(600,1292)],CE=[(300,1343+3),(600,1330)])
C96=dict(S=[(300,570),(400,531),(500,492),(600,455),(700,420),(800,383),(900,349),(1000,312),(1050,293)],F1=[(420,577),(480,556),(600,509),(700,468),(800,423),(850,412),(950,374),(1050,333),(1120,304)],F2=[(480,606),(600,553),(700,510),(800,467),(850,446),(950,406),(1050,364),(1135,324)],PL=[(860,443),(950,405),(1050,362),(1135,322)])
v=K.verre("vitre_porte"); l=np.linspace(0,v.longueur_mm,1200); G=K.exterieur(v.a(l),12.0); G=G[(G[:,1]<15.2)]; G=G[np.argsort(G[:,2])]; PO.vitre_poignee(); c0=K.C("vitre_porte"); A=K.point(c0.a(np.arange(1180.,1741.,5))); A=A[np.argsort(A[:,2])]
yi=lambda C,x: np.interp(x,*np.array(C).T)
def ecart(w,C,P): q=proj(w,P); return q[:,1]-yi(C,q[:,0])
print("verre vu sur N964BL, ecart au bas du joint (px) :",[(int(a),*ecart(w2,C96["S"],[np.interp(a,G[:,2],G[:,0]),np.interp(a,G[:,2],G[:,1]),a]).round(1)) for a in range(-140,-119,4)])
print("ceinture : N/p14", )
res={}
for nom in ("S","F1","F2"):
    R=[]
    for a in np.arange(-140,-119.9,2.5):
        x0=[np.interp(a,A[:,2],A[:,0]),np.interp(a,A[:,2],A[:,1])]; f=lambda p:[*ecart(w1,C14[nom],[p[0],p[1],a]),*ecart(w2,C96[nom],[p[0],p[1],a])]
        s=least_squares(f,x0); R.append((a,*s.x,s.cost)); 
    res[nom]=np.array(R); print(nom,"a, x, y, cout\n",res[nom])
print("notre arete (a,x,y)",[(a,round(np.interp(a,A[:,2],A[:,0]),2),round(np.interp(a,A[:,2],A[:,1]),2)) for a in np.arange(-140,-119.9,2.5)]); print("notre verre (a,x,y)",[(a,round(np.interp(a,G[:,2],G[:,0]),2),round(np.interp(a,G[:,2],G[:,1]),2)) for a in np.arange(-140,-119.9,2.5)])
