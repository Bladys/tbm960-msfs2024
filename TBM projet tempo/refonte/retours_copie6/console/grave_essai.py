# atlas commun d'essai (toutes les zones) dans essai/atlas, puis mailles des gravures du plafond posees sans Blender -> essai/gravures.npz
import sys,json,os,glob; T="H:/TBM 980/TBM 960/TBM projet tempo/"; C=T+"refonte/retours_copie6/console/essai/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"cockpit_d/zones/planche_centre/src"]
import numpy as np, essai as ES, gravures as GR; A_=C+"atlas"; F=[T+"cockpit_d/zones/%s/sortie/gravures.json"%z for z in ("coque","planche_centre","planche_cotes","console","volants","plafond","sieges")]; GR.dessine(A_,[f for f in F if os.path.exists(f)]); GR.matiere=lambda *a,**k:None; GR.pose_voyants=lambda *a:None; ES.OBJ.clear()
L=json.load(open(F[5],encoding="utf-8")); L["gravures"]=[e for e in L["gravures"] if e["plan"]=="superieur" and not e.get("noeud")]; GR.pose("plafond",L,A_); p=ES.OBJ[-1].piece; V=np.asarray(p.v)*.0254; P=[];U=[]
for f,u in zip(p.f,p.uv):
    for i in range(1,len(f)-1): P.append(V[[f[0],f[i],f[i+1]]]); U.append((u[0],u[i],u[i+1]))
P=np.array(P); U=np.array(U,float); U[...,1]=1-U[...,1]; N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-20; np.savez(C+"gravures.npz",P=P,U=U,N=np.repeat(N[:,None],3,1)); print(len(P),"triangles de gravures")
