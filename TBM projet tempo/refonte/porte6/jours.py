"""jours.py <projet/> <prefixe de sortie> <k/n> : JOURS vus de l'interieur, dans toutes les directions, depuis plusieurs positions de tete (porte fermee).
Faces de dos ignorees comme dans le jeu ; sieges, masques, volants et pare-soleil enleves (ils couperaient les fenetres en morceaux).
Un jour = zone par ou l'on voit dehors (vitre ou pas) dont le plus grand cercle inscrit fait moins de 4 cm de rayon a la distance de la peau : trop mince pour une fenetre.
Ecrit <prefixe>_k.json : tete, direction, taille cm2, epaisseur mm, longueur mm, point 3D (repere modele, m) ; images <prefixe>_<tete>_<dir>.jpg (rouge = jour) seulement s'il y en a."""
import sys, json, numpy as np
from scipy import ndimage as nd
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=sys.argv[1]; S0=sys.argv[2]; k,n=map(int,sys.argv[3].split("/")); sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
from rendu import Scene, regarde
from PIL import Image
TETES=dict(pilote=(.32,.566,-3.62),pilote_haut=(.05,.80,-3.70),pilote_avant=(.25,.55,-3.05),pilote_droit=(.10,.60,-3.35),copilote=(-.32,.566,-3.62),derriere_pilote=(.25,.70,-4.05),photo21=(.25,.78,-3.60),allee_av=(0,.60,-4.60),passager_g=(.33,.35,-5.30),passager_d=(-.33,.35,-5.30))
DIRS=dict(av=(0,0,1),ar=(0,0,-1),g=(1,0,0),d=(-1,0,0),h=(.02,1,.02),b=(.02,-1,.02)); DEH={"AILE_GAUCHE","AILE_DROITE","CAPOT"}
def garde(m,n,mat): return not (m=="COCKPIT" and n.startswith(("SIE_","VOL_","SUP_032"))) and not (m=="CABINE" and "SIEGES" in mat)
S=Scene(["FUSELAGE","EMPENNAGE","PORTES","CABINE","CAPOT","COCKPIT","AILE_GAUCHE","AILE_DROITE"],{},livree=None,niveau=0,dossier=PR+"model",garde=garde)
deh=np.array([p["module"] in DEH for p in S.pieces]); op=S.C==0; W=560; R=[]; dd=deh[S.M]
def lance(g,K,**q):
    for i in range(4):
        try: return S.lance(g,K,W,W,**q)
        except AssertionError:
            if i==3: raise
import os
SUIVI=S0+"_%d_%d_suivi.json"%(k,n); FAITES=[]
if os.path.exists(SUIVI) and os.path.getmtime(SUIVI)>os.path.getmtime(PR+"model/TBM960_CABINE_LOD0.gltf"): FAITES,R=json.load(open(SUIVI))
for a,b in [(a,b) for a in TETES for b in DIRS][k::n]:
    if [a,b] in FAITES: continue
    o=np.array(TETES[a]); K=np.asarray(regarde(tuple(o),tuple(o+np.array(DIRS[b],float)),1.0),float); I=lance(op&~dd,K)[0]; J,_,_,z=lance((S.C!=1)&~dd,K,deux=True)
    t=I<0; L,m=nd.label(t); fw,r,tg=K[3:6],K[6:9],K[9]; h=np.cross(r,fw); N=np.zeros((W,W,3)); N[~t]=120; N[t]=(120,150,200); mauvais=0; dt=nd.distance_transform_edt(np.pad(t,1,mode="edge"))[1:-1,1:-1]
    for i,sl in enumerate(nd.find_objects(L),1):
        e=L[sl]==i; ct=int(e.sum())
        if ct<5: continue
        y,x=np.nonzero(e); y=y+sl[0].start; x=x+sl[1].start; zz=z[y,x]; j=J[y,x]>=0
        if not j.any(): zm=.6; gn=1.
        else: zm=float(np.median(zz[j]))
        ra=float(dt[y,x].max())*2/W*zm; q=int(np.argmax(dt[y,x])); V=fw+r*((x[q]+.5)/W*2-1)+h*(1-(y[q]+.5)/W*2); lo=max(np.ptp(x),np.ptp(y))*2/W*zm
        bord=x.min()==0 or y.min()==0 or x.max()==W-1 or y.max()==W-1
        if ra>.04 or (bord and ra>.015): continue
        zq=float(z[y[q],x[q]]); P=o+V*(zq if j[q] else zm); V=V/np.linalg.norm(V)
        if j[q]:
            c=abs(float(S.G[J[y[q],x[q]]]@V))
            if c<.25: continue
        R.append(dict(tete=a,dir=b,cm2=round(ct*(2/W*zm)**2*1e4,1),epais_mm=round(ra*2000,1),long_mm=round(lo*1000),point=[round(float(v),3) for v in P])); N[y,x]=(255,0,0); mauvais+=1
    if mauvais: Image.fromarray(N.astype(np.uint8)).save(S0+"_%s_%s.jpg"%(a,b))
    FAITES.append([a,b]); json.dump([FAITES,R],open(SUIVI,"w")); print(a,b,flush=True)
json.dump(R,open(S0+"_%d.json"%k,"w"))
for d in sorted(R,key=lambda d:-d["cm2"])[:14]: print(d["cm2"],"cm2",d["epais_mm"],"x",d["long_mm"],"mm",d["tete"],d["dir"],d["point"],flush=True)
