# $PY mesv1.py : memes mesures sur la version 1 (pieces6_prise_v1.py avec l'ancienne vitre_poignee de pieces6_porte.avant_v2.txt), par rapport au meme bord droit
import sys,types; T="H:/TBM 980/TBM 960/TBM projet tempo/"; S=T+"refonte/porte6/src/"; sys.dont_write_bytecode=True; sys.path.insert(0,S); import numpy as np, peau as K
import pieces6_prise as P2, pieces6_porte as M2; P2._table(); nu=P2._lit; P2._ordinaire()
for k in ("vitre_porte6","verre_vitre_porte6"): K._MEMO.pop(k,None)
m=types.ModuleType("pieces6_porte"); m.__file__=S+"pieces6_porte.py"; exec(compile(open(S+"travail_prise/pieces6_porte.avant_v2.txt",encoding="utf-8").read(),"avant","exec"),m.__dict__); sys.modules["pieces6_porte"]=m
import pieces6_prise_v1 as P1
X=np.linspace(322,506,93); print("v1 volume plein cm3, epaisseur",P2.volume(P1.surface,X,np.linspace(0,4,241))); print("v2 volume plein cm3, epaisseur",P2.volume(P2.surface,np.linspace(322,512,96),np.linspace(0,4,241)))
def vu(surf,x,oeil,v=np.linspace(0,4,401)):
    """depassement de la silhouette (mm, au droit du bord de S) devant l'ebrasement a bord droit, regard donne"""
    r=[]
    for xx in x:
        T_=P2._lit(np.array([xx])); P,W,N=(a[0] for a in P2._repere(T_)); L=np.cross(W,N); d=P-np.array(oeil); f=lambda S:((S-P)@W-(S-P)@N*0-(-(S-P)@N)*(d@W)/(-(d@N)))*25.4
        H=P2._hermite({k:np.repeat(a,200,0) for k,a in T_.items()},np.linspace(0,1,200)); S=surf(np.full(len(v),xx),v); r.append((f(S).max()-f(H).max(),((S-P)@W).max()*25.4-((H-P)@W).max()*25.4))
    return np.array(r)
exec(open(S+"travail_prise/cameras.py").read()); x=np.linspace(330,506,45)
for nom,o in (("oeil du pilote",(12.6,22.28,-142.5)),("camera c",VUES["c"][1])):
    for n,su in (("v1",P1.surface),("v2",P2.surface)): r=vu(su,x,o); print(nom,n,"depassement vu max %.1f"%r[:,0].max(),"; de face %.1f"%r[:,1].max())
import pickle
V=pickle.load(open(S+"travail_porte/voisins.pkl","rb")); ob=pickle.load(open(S+"travail_prise/objets.pkl","rb")); b1,b2=(P(*np.meshgrid(np.linspace(330,500,70),np.linspace(1,3.9,60))) for P in (P1.surface,P2.surface))
for a in V:
    if a[2] in("TAB_GRIFFES","TAB_CORPS"): print(a[2],"sommets, au bossage v1 %.1f v2 %.1f"%(P2._mesh_dist(b1,a[4]),P2._mesh_dist(b2,a[4])))
print("v1",{k:round(v,1) for k,v in P1.mesures().items() if not isinstance(v,dict)}); e=P1._lit(X)["e"]/P1.SAILLIE; print("v1 longueur a 5 %%: %.0f, mi-hauteur %.0f"%((e>.05).sum()*2,(e>.5).sum()*2))
