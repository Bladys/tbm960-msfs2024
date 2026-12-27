"""stations.py [module] : stations de l'encadrement du pare-brise pres du coin bas, et triangles de l'encadrement"""
import sys, os, json, numpy as np, importlib.util
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path[:0]=[W+"src"]
if os.environ.get("ANCIEN")!="1":
    import cotes_fuselage as F, surface_fuselage as SV
    F.PARE_BRISE=[tuple(p) for p in json.load(open("pare_brise_corrige2.json"))]; _z=np.load("verriere_propose.npz"); SV._V=(_z["th"],_z["a"],_z["R"],_z["sth"],_z["sa"])
sp=importlib.util.spec_from_file_location("pieces_fus_vitrage",os.environ.get("MODULE","../../src/pieces_fus_vitrage.py")); V=importlib.util.module_from_spec(sp); sp.loader.exec_module(V); T=V.T
K,C,U,P,Cb,Ch,xm=V._pb(); LU=T.longueur(U,False); Wn=T._dehors(U,False); Wn=Wn if (Wn[len(Wn)//2]@[-1,0])>0 else -Wn; norme=V.repere_pb(LU,P); vu={}; vrai=V.couronne
def espion(K,R,D,fins,**k): vu.update(R=R,D=D); return vrai(K,R,D,fins,**k)
V.couronne=espion; V.cadre_pb(U,P,LU,Wn,norme); R,D=vu["R"],vu["D"]; print("points",R.shape,"triangles",R.shape[0]*R.shape[1]*2); m=norme(LU); S=[]
for i in np.nonzero(R[:,0,0]<.01)[0]:
    s=m[np.linalg.norm(U-R[i,0],axis=1).argmin()]
    if 24<s<40: S.append((s,[V.K0.point(R[i,q][None],np.array([D[i,q]]))[0].round(2).tolist() for q in (0,5,6,7)]))
for s,X in sorted(S,key=lambda t:t[0]): print("s %.2f"%s,X)
