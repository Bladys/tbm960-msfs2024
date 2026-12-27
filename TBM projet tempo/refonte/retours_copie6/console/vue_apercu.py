# meme rendu que refonte/porte6/vue_ciel.py, avec le module TABLETTE en plus : vue_apercu.py <avant|apres> [pose=100|0] [anim=...] nom=o:t:champ ...   (apres : casier neuf d'essai/casier.npz a la place de l'ancien)
import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; C=T+"refonte/retours_copie6/console/"; qui=sys.argv[1]; V=sys.argv[2:]; sys.argv=sys.argv[:1]; sys.path[:0]=[T+"refonte/exterieur/travail",T+"cockpit_d/socle"]
import rendu; PR=C+"essai/projet/" if qui=="apres" else T+"cockpit_d/integration/final/projet/"; rendu.PROJET=PR; from rendu import Scene,rend,regarde
AN={}
for v in [v for v in V if v.startswith("anim=")]: a,m=v[5:].split("@"); a,t=a.split(":"); AN.setdefault(m,{})[a]=float(t)
MO=["FUSELAGE","PORTES","CABINE","COCKPIT"]+(["TABLETTE"] if "tablette" in V else []); S=Scene(MO,AN,livree=None,niveau=0,dossier=PR+"model",q=2048); rendu.FORCE_SOLEIL=0.
if qui=="apres":
    import repere as R; B=R.PLANS["bandeau"]; z=np.load(C+"essai/casier.npz"); q=B.uv(S.P/.0254); no=np.array([p["noeud"] for p in S.pieces])[S.M]; g=(no=="COCKPIT_PLANCHE_CENTRE")&(q[...,0].min(1)>165)&(q[...,0].max(1)<392)&(q[...,1].min(1)>-24.5)&(q[...,1].max(1)<41.5)&(q[...,2].max(1)<-1.3)&(q[...,2].min(1)>-262)
    print("anciennes faces du casier retirees",int(g.sum())); k=~g; n=len(z["P"]); S.pieces.append(dict(module="COCKPIT",noeud="CASIER_NEUF",mat="CKP_PLANCHE_A",alb="../texture/ESSAI_CASIER_ALBD.png",comp="../texture/ESSAI_CASIER_COMP.png",norm="../texture/ESSAI_CASIER_NORM.png",fac=np.ones(4),me=1,ru=1,deux=False,masque=False,cat=0,deb=0,n=n,prim=(0,0)))
    e=next(p["alb"] for p in S.pieces if p["noeud"]=="COCKPIT_PLANCHE_CENTRE" and p["alb"]); print("chemin des images :",e); 
    for c in("alb","comp","norm"): S.pieces[-1][c]=e.rsplit("/",1)[0]+"/ESSAI_CASIER_%s.png"%dict(alb="ALBD",comp="COMP",norm="NORM")[c] if "/" in e else "ESSAI_CASIER_%s.png"%dict(alb="ALBD",comp="COMP",norm="NORM")[c]
    S.P=np.vstack([S.P[k],z["P"]]);S.N=np.vstack([S.N[k],z["N"]]);S.U=np.vstack([S.U[k],z["U"]]);S.M=np.r_[S.M[k],np.full(n,len(S.pieces)-1)];S.C=np.r_[S.C[k],np.zeros(n,np.uint8)]
    import os
    if os.path.exists(C+"essai/gravures.npz"):
        z=np.load(C+"essai/gravures.npz"); Z=R.PLANS["superieur"]; no=np.array([p["noeud"] for p in S.pieces])[S.M]; g=no=="PLAFOND_GRAVURES"; q=S.P.mean(1)/.0254; i=np.flatnonzero(g); u=np.array([Z.uv(q[k]) for k in i]); i=i[(u[:,1]<62)&(u[:,1]>-6)&(u[:,2]<.6)&(u[:,2]>-1)]; k=np.ones(len(S.P),bool); k[i]=False; w=S.pieces[S.M[i[0]]]; S.pieces.append({**w,"alb":w["alb"].rsplit("/",1)[0]+"/ESSAI_GRAVURES_ALBD.png"}); n=len(z["P"]); print("gravures :",len(i),"->",n)
        S.P=np.vstack([S.P[k],z["P"]]);S.N=np.vstack([S.N[k],z["N"]]);S.U=np.vstack([S.U[k],z["U"]]);S.M=np.r_[S.M[k],np.full(n,len(S.pieces)-1)];S.C=np.r_[S.C[k],np.full(n,w["cat"],np.uint8)]
    e1,e2=S.P[:,1]-S.P[:,0],S.P[:,2]-S.P[:,0]; g=np.cross(e1,e2); l=np.linalg.norm(g,axis=1); S.A=l/2; S.G=g/(l[:,None]+1e-20); d1,d2=S.U[:,1]-S.U[:,0],S.U[:,2]-S.U[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; S.det=det; r=1/np.where(abs(det)<1e-14,1e-14,det); S.TA=(e1*d2[:,1:2]-e2*d1[:,1:2])*r[:,None]; S.TB=(e2*d1[:,0:1]-e1*d2[:,0:1])*r[:,None]; S.dens=np.sqrt(abs(det)/2/np.maximum(S.A,1e-14))
for v in V:
    if v=="tablette" or v.startswith("anim="): continue
    n,r=v.split("="); o,t,c=r.split(":"); rend(S,regarde(tuple(map(float,o.split(","))),tuple(map(float,t.split(","))),float(c)),1200,800,C+"vues/%s.jpg"%n,mode="jeu",ombres=False,expo=1.5); print(n,flush=True)
