# montage.py : remplace rendu.Scene par la scene d'essai (modele monte - pieces remplacees + pieces neuves). ESSAI=avant donne l'etat actuel.
import sys, os, json, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; E=T+"refonte/porte6/src/travail/cab_montage/"; sys.dont_write_bytecode=True; sys.path.insert(0,T+"refonte/exterieur/travail")
import rendu
PR=T+"cockpit_d/integration/final/projet/"
_Base=rendu.Scene
AV=np.load(E+"avant.npz"); META=json.loads(str(AV["meta"])); OTE=np.load(E+"ote.npy"); NZ=np.load(E+"neuf.npz"); NK=json.loads(str(NZ["K"]))
CLE={(p["module"],tuple(p["prim"]),p["noeud"],p["mat"]):p for p in META}
H=.0254
class Essai(_Base):
    def __init__(self, modules=rendu.TOUT, temps=rendu.FERME, livree=None, niveau=0, q=2048, saute=("IMMAT","GPU_CABLE","CABLE_PP"), dossier=None, garde=None, quoi=None, porte_t=None):
        _Base.__init__(self, modules, temps, livree, niveau, q, saute, PR+"model", garde)
        quoi=quoi or os.environ.get("ESSAI","apres"); self.neuves=np.zeros(len(self.P),bool); self.cle=None
        mat_mv=None
        if porte_t:
            sys.path.extend([T+"refonte/porte6/src/travail/cab_montage/fige",T+"refonte/avion/src/fuselage"]); import mouvement_fus as KM, pieces6_mecanisme as Z; Z.applique_mouvement(); mat_mv=KM.etat(pilote=porte_t)
        self.mobile=np.zeros(len(self.P),bool); grp=np.array(["FUSELAGE"]*len(self.P),dtype=object)
        keep=np.ones(len(self.P),bool); P_,N_,U_,M_,C_=[self.P],[self.N],[self.U],[self.M],[self.C]
        if quoi=="apres":
            for p in self.pieces:
                k=(p["module"],tuple(p["prim"]),p["noeud"],p["mat"]); m=CLE.get(k)
                if m: keep[p["deb"]:p["deb"]+p["n"]]=~OTE[m["deb"]:m["deb"]+m["n"]]
            P0,N0,I=NZ["P"],NZ["N"],NZ["I"]; base=len(self.P)
            for j,kk in enumerate(NK):
                if kk["module"] not in modules: continue
                if garde and not garde(kk["module"],kk["nom"],kk["mat"]): continue
                s=I==j; X=P0[s]; NO=N0[s]; NO=NO/(np.linalg.norm(NO,axis=2,keepdims=True)+1e-20); g=kk["groupe"]
                if mat_mv is not None and g in mat_mv:
                    M=mat_mv[g]; X=((X/H)@M[:3,:3].T+M[:3,3])*H; R=np.linalg.inv(M[:3,:3]); NO=NO@R; NO/=np.linalg.norm(NO,axis=2,keepdims=True)+1e-20
                verre=kk["mat"].startswith("vitre") or "verre" in kk["mat"] and kk["mat"]!="z_verre_noir"
                self.pieces.append(dict(module=kk["module"],noeud=kk["nom"],mat="NEUF_"+kk["mat"],alb=None,comp=None,norm=None,fac=np.array(list(kk["coul"])+[.35 if verre else 1.]),me=kk["met"],ru=kk["rug"],deux=False,masque=False,cat=2 if verre else 0,deb=base,n=len(X),prim=None,groupe=g,src=kk["src"]))
                P_.append(X); N_.append(NO); U_.append(np.zeros((len(X),3,2))); M_.append(np.full(len(X),len(self.pieces)-1)); C_.append(np.full(len(X),2 if verre else 0,np.uint8)); base+=len(X)
        P,N,U,M,C=(np.concatenate(a) for a in (P_,N_,U_,M_,C_)); keep=np.r_[keep,np.ones(len(P)-len(keep),bool)]
        self.P,self.N,self.U,self.M,self.C=P[keep],N[keep],U[keep],M[keep],C[keep]
        P=self.P; e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0]; g=np.cross(e1,e2); l=np.linalg.norm(g,axis=1); self.A=l/2; self.G=g/(l[:,None]+1e-20)
        d1,d2=self.U[:,1]-self.U[:,0],self.U[:,2]-self.U[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; self.det=det; r=1/np.where(np.abs(det)<1e-14,1e-14,det); self.TA=(e1*d2[:,1:2]-e2*d1[:,1:2])*r[:,None]; self.TB=(e2*d1[:,0:1]-e1*d2[:,0:1])*r[:,None]; self.dens=np.sqrt(np.abs(det)/2/np.maximum(self.A,1e-14))
rendu.Scene=Essai
