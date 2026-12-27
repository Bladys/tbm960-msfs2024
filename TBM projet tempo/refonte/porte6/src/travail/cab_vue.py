"""Vues hors jeu de la cabine avec les parois neuves.  python cab_vue.py <dossier> <mode> nom=ox,oy,oz:tx,ty,tz:champ ...   (mode : jeu, zebre, facette) ; charge() rend la scene pour les controles"""
import sys, os, json, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; FIN=T+"cockpit_d/integration/final/projet/"; AT=T+"refonte/porte6/atelier_cabine/"
sys.path[:0]=[T+"refonte/exterieur/travail",T+"refonte/porte6/src"]; ARG=sys.argv[1:]; sys.argv=sys.argv[:1]
import rendu; from rendu import Scene, rend, regarde; import peau as K
CH="P N U M C A G det TA TB dens".split()
def doublure_poste():
    """remplissage du poste pour l'apercu seulement : les decoupes de S des panneaux de l'equipe poste, nues"""
    f=T+"refonte/porte6/atelier_cabine/forme_poste_nu.npz"
    if not os.path.exists(f):
        P=[];N=[];U=[]
        for n in ("poste_haut_g","poste_haut_d","poste_bas_g","poste_bas_d","plafond_poste"):
            e,t=K.decoupe(n); m=K.panneau(e,t,bord_mm=1.5,retombee_mm=6,garde_mm=0,n_arc=1,pas_mm=30,maille_mm=(60,110)); t=m.triangles(); P.append(m.V[t]*.0254); N.append(m.N[t]); U.append(m.UV[t]/25.4)
        P=np.concatenate(P); np.savez(f,P=P,N=np.concatenate(N),U=np.concatenate(U),I=np.zeros(len(P),int),K=json.dumps([dict(noeud="POSTE_NU",mat="garniture_claire",planche="C",coul=[.60,.53,.42],rug=.6,met=0)]))
def charge(neuf=True, mods=("cabine_parois","cale_meubles","poste_nu"), plus=(), garde=None):
    rendu.PROJET=FIN; doublure_poste()
    S=Scene(["FUSELAGE","EMPENNAGE","PORTES","CABINE","CAPOT","COCKPIT","TABLETTE",*plus],{},livree=None,niveau=0,dossier=FIN+"model",q=2048,**(dict(garde=garde) if garde else {}))
    if not neuf: return S
    c=S.P.mean(1); f=lambda k:np.array([str(p[k]) for p in S.pieces],object)[S.M]; mat,md,no=f("mat"),f("module"),f("noeud"); h=c/.0254; h=np.stack([h[:,0],h[:,1],h[:,2]],1)
    a_=lambda *k:np.array([any(x in b for x in k) for b in mat]); cab=md=="CABINE"
    ote=cab&a_("CABINE_PAROIS","MEUBLES","MOQUETTE","CARBONE"); ote|=(md=="FUSELAGE")&a_("CABINE_PAROIS")&(h[:,2]<-140)
    e=np.full(len(h),-999.0); g=(np.abs(h[:,2]+200)<55)&(md!="COCKPIT")&(np.abs(h[:,0])<27); g&=(a_("HUBLOT")|np.array([n.startswith("ISSUE") for n in no])); e[g]=K.vers_carte(h[g])[1]
    ote|=a_("HUBLOT")&(e>-40)&~np.array(["PORTE" in n for n in no]); ote|=np.array([n.startswith("ISSUE") for n in no])&(e>-20)&~np.array([("CACHE" in n or "POIGNEE" in n) for n in no])
    ote|=cab&a_("LAMPE"); ote|=np.array([n=="PORTES_MESH" for n in no])&(h[:,0]<-9)&(h[:,2]<-169)&(h[:,2]>-196)      # ISSUE_CADRE, refait
    print("faces otees",int(ote.sum()), {k:int((ote&(mat==k)).sum()) for k in set(mat[ote])},flush=True)
    for k in CH: setattr(S,k,getattr(S,k)[~ote])
    ta=json.load(open(T+"refonte/avion/src/fuselage/matieres.json"))
    for m in mods:
        Z=np.load(AT+"forme_%s.npz"%m); L=json.loads(str(Z["K"])); n0=len(S.pieces); im=dict(R="BANDES",U="BANDES",M="MOQUETTE",X="CARBONE")
        for k in L:
            n_=im.get(k["planche"]); q=lambda e:"TBM960_%s_%s.png"%(n_,e) if n_ else None; v=k["mat"]=="vitre_cabine"
            S.pieces.append(dict(module=m,noeud=k["noeud"],mat=k["mat"],alb=q("ALBD"),comp=q("COMP"),norm=q("NORM"),fac=np.array([*((1,1,1) if n_ else (.25,.4,.6) if v else k["coul"]),.35 if v else 1.0]),me=1 if n_ else k["met"],ru=1 if n_ else k["rug"],deux=False,masque=False,cat=2 if v else 1 if k["planche"]=="U" else 0,deb=0,n=0))
        P=Z["P"].astype(float); U=Z["U"].astype(float).copy(); pl=np.array([k["planche"] for k in L])[Z["I"]]; U[:,:,1]=1-U[:,:,1]
        for l,n_ in (("M","MOQUETTE"),("X","CARBONE")): U[pl==l]*=25.4/ta[n_]["cote_mm"]
        e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0]; x=np.cross(e1,e2); l=np.linalg.norm(x,axis=1); d1,d2=U[:,1]-U[:,0],U[:,2]-U[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; r=1/np.where(np.abs(det)<1e-14,1e-14,det)
        aj=dict(P=P,N=Z["N"].astype(float),U=U,M=Z["I"]+n0,C=np.array([p["cat"] for p in S.pieces[n0:]],np.uint8)[Z["I"]],A=l/2,G=x/(l[:,None]+1e-20),det=det,TA=(e1*d2[:,1:2]-e2*d1[:,1:2])*r[:,None],TB=(e2*d1[:,0:1]-e1*d2[:,0:1])*r[:,None],dens=np.sqrt(np.abs(det)/2/np.maximum(l/2,1e-14)))
        for k,v in aj.items(): setattr(S,k,np.concatenate([getattr(S,k),v]))
    return S
if __name__=="__main__":
    S=charge(); print("triangles",len(S.P),flush=True); os.makedirs(ARG[0],exist_ok=True)
    for v in ARG[2:]:
        n,r=v.split("="); o,t,f=r.split(":"); p=lambda s:tuple(float(x) for x in s.split(",")); k=dict(etiquettes=False,verres=False) if ARG[1]!="jeu" else {}
        rend(S,regarde(p(o),p(t),float(f)),1200,800,ARG[0]+"/%s.jpg"%n,soleil=(.5,.8,-.2),mode=ARG[1],**k); print(n,flush=True)
