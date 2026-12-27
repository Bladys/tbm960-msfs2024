# joint.py <essai> : a chaque joint coque/paroi, decompose le rouge des deux cotes : contact propre, lumiere, contact du poste
import sys,json,numpy as np; sys.path[:0]=["refonte/avion/src","cockpit_d/socle"]; import gltf_np as G, ensemble as EN; from PIL import Image; from scipy.spatial import cKDTree
L="refonte/retours_copie6/lumiere/"; EN.SORT=L+"ens_poste"; r=EN.reference(); D=json.load(open(L+"ombres/%s_marches.json"%sys.argv[1],encoding="utf-8")); q=[e for e in D["marches"] if e["cartes"][0].startswith("CKP_COQUE") and "PAROIS" in e["cartes"][1] and e["meme_couleur"]]; J=np.array([e["point"] for e in q])
E=np.load(L+"ens/fus_C.npz"); n=E["C"].shape[0]; k=4096//n; P=np.asarray(np.load("refonte/porte6/montage/fus/parois_position.npy",mmap_mode="r")[::-1][k//2::k,k//2::k]); m=E["C"]; pp=np.c_[P[m][:,0],P[m][:,2],-P[m][:,1]]*.0254
red=lambda f,n:np.asarray(Image.open(f).convert("RGB").resize((n,n)))[...,0]/255.
ra,rs=red(L+"essai/%s/TBM960_CABINE_PAROIS_COMP.png"%sys.argv[1],n)[m],red(L+"essai/soir/TBM960_CABINE_PAROIS_COMP.png",n)[m]; V=E["V"].astype(float)[m]; Q=E["Q"].astype(float)[m]; T=cKDTree(pp)
d=G.Modele("cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf"); j=d.j; rg=np.random.default_rng(1); X_,U_=[],[]
for nn,(i,kk),mat,X,I in d.morceaux():
    if nn!="COCKPIT_COQUE" or not mat["name"].startswith("CKP_COQUE"): continue
    a=j["accessors"][j["meshes"][d.N[i]["mesh"]]["primitives"][kk]["attributes"]["TEXCOORD_0"]]; v=j["bufferViews"][a["bufferView"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); ct={5126:np.float32,5123:np.float16}[a["componentType"]]; s=v.get("byteStride",0) or np.dtype(ct).itemsize*2
    uv=np.stack([np.frombuffer(d.b,ct,2,o+e*s) for e in range(a["count"])]).astype(float); t=X[I]; ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1); N=int(6e5*ar.sum()/2/3)+1000; z=rg.choice(len(I),N,p=ar/ar.sum()); b=rg.dirichlet((1,1,1),N); X_.append((t[z]*b[...,None]).sum(1)); U_.append((uv[I[z]]*b[...,None]).sum(1))
X=np.concatenate(X_); U=np.concatenate(U_); S=cKDTree(X); f=lambda M:M[(U[:,1]%1*M.shape[0]).astype(int)%M.shape[0],(U[:,0]%1*M.shape[1]).astype(int)%M.shape[1]]
VC=f(np.load(L+"ens_poste/coque.npy").astype(float)); cc=f(red("cockpit_d/zones/coque/sortie/texture/CKP_COQUE_COMP.png",2048)); ce=f(red(L+"essai/%s/CKP_COQUE_COMP.png"%sys.argv[1],2048))
o=np.argsort([-e["ecart"] for e in q]); 
for g,z in (("haut",J[:,1]>.5),("pieds",J[:,1]<.1),("milieu",(J[:,1]>=.1)&(J[:,1]<=.5))):
    H=[]
    for x in J[z]:
        a=[i for i in T.query_ball_point(x,.03) if np.linalg.norm(pp[i]-x)>.006]; c=[i for i in S.query_ball_point(x,.03) if np.linalg.norm(X[i]-x)>.006]
        if len(a)>5 and len(c)>5: H.append([np.median(y[w]) for y,w in ((rs,a),(V/r,a),(Q,a),(ra,a),(cc,c),(VC/r,c),(ce,c))])
    print(g, int(z.sum()), "distances paroi %.3f coque %.3f"%(np.median(T.query(J[z])[0]) if z.any() else 0,np.median(S.query(J[z])[0]) if z.any() else 0))
    if not H: continue
    H=np.array(H); print(g,len(H),"PAROI contact %.2f lumiere/r %.2f contact poste %.2f final %.2f | COQUE contact %.2f lumiere/r %.2f final %.2f"%tuple(np.median(H,0)))
print("detail des joints au-dela de 10 %")
for e in sorted([e for e in q if e["ecart"]>.1],key=lambda e:(e["point"][1]>.5,round(e["point"][0],1),e["point"][2])):
    x=np.array(e["point"]); a=[i for i in T.query_ball_point(x,.03) if np.linalg.norm(pp[i]-x)>.008]; c=[i for i in S.query_ball_point(x,.03) if np.linalg.norm(X[i]-x)>.008]
    if len(a)>5 and len(c)>5: print("x %5.1f y %5.1f a %6.1f mesure coque %.2f paroi %.2f | paroi contact %.2f lum %.2f poste %.2f fin %.2f | coque contact %.2f lum %.2f fin %.2f"%(*(x/.0254),*e["ombre"],*[np.median(y[a]) for y in (rs,V/r,Q,ra)],*[np.median(y[c]) for y in (cc,VC/r,ce)]))
