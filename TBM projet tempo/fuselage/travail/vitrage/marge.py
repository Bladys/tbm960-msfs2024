"""marge.py -- fichier.blend : la bavette (anneau 7 de l'encadrement, version de src) reste-t-elle sous le dessus de la casquette ? echantillonne le bord entre les stations"""
import sys, os, json, numpy as np, importlib.util, bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path[:0]=[W+"src"]; IN=.0254
bpy.ops.wm.open_mainfile(filepath=A[0]); o=bpy.data.objects["CABINE_CASQUETTE"]; me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); b=BVHTree.FromPolygons(v.tolist(),[tuple(p.vertices) for p in me.polygons])
if os.environ.get("ANCIEN")!="1":
    import cotes_fuselage as F, surface_fuselage as SV
    F.PARE_BRISE=[tuple(p) for p in json.load(open("pare_brise_corrige2.json"))]; _z=np.load("verriere_propose.npz"); SV._V=(_z["th"],_z["a"],_z["R"],_z["sth"],_z["sa"])
sp=importlib.util.spec_from_file_location("pieces_fus_vitrage",os.environ.get("MODULE","../../src/pieces_fus_vitrage.py")); V=importlib.util.module_from_spec(sp); sp.loader.exec_module(V); T=V.T; K0=V.K0
K,C,U,P,Cb,Ch,xm=V._pb(); LU=T.longueur(U,False); Wn=T._dehors(U,False); Wn=Wn if (Wn[len(Wn)//2]@[-1,0])>0 else -Wn; norme=V.repere_pb(LU,P); vu={}; vrai=V.couronne
def espion(K,R,D,fins,**k): vu.update(R=R,D=D); return vrai(K,R,D,fins,**k)
V.couronne=espion; V.cadre_pb(U,P,LU,Wn,norme); R,D=vu["R"],vu["D"]; m=norme(LU); g=[i for i in np.nonzero(R[:,0,0]<.01)[0]]; S=[m[np.linalg.norm(U-R[i,0],axis=1).argmin()] for i in g]; g=[i for i,s in sorted(zip(g,S),key=lambda t:t[1]) if s<35.0]
X=np.array([K0.point(R[i,7][None],np.array([D[i,7]]))[0] for i in g]); L=np.array([K0.point(R[i,6][None],np.array([D[i,6]]))[0] for i in g]); pire=9; hors=0; tot=0
for i in range(len(X)-1):
    for t in np.linspace(0,1,9):
        q=X[i]*(1-t)+X[i+1]*t; l=L[i]*(1-t)+L[i+1]*t; ua=K0.de_points(q[None]); no=K0.normale(ua)[0]; h=b.ray_cast(Vector(q),Vector(no),3.0); tot+=1
        if h[0] is None: hors+=1; print("bord hors de la casquette vers",q.round(2)); continue
        pire=min(pire,h[3])
        # longueur de la bavette visible au-dela du bord, et marche au bord
print("marge sous le dessus : au moins %.3f in ; points hors de la casquette %d sur %d"%(pire,hors,tot))
