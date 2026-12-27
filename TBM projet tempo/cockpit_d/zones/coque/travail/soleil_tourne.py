"""soleil_tourne.py : pare-soleil de 0 a -62 degres : feuille contre plafond, montants et porte (deux sens d'axe essayes par le controle du socle ; ici celui de mouvements.json, repere x a gauche)"""
import json, numpy as np
g={}; exec(open("croise.py",encoding="utf8").read().split('if __name__')[0],g); K=g["coque"]("b"); M={m["noeud"]:m for m in json.load(open("../sortie/mouvements.json",encoding="utf8"))}
def tourne(T,p,a,t): a=a/np.linalg.norm(a); c,s=np.cos(t),np.sin(t); q=T-p; return p+q*c+np.cross(a,q)*s+(q@a)[...,None]*a*(1-c)
D=np.load("porte_coin.npz",allow_pickle=True); print("porte :",list(D.files)[:6])
C={"/".join(k):t for k,t in K.items() if k[0] in ("COQ_PLAFOND","COQ_PAROI_G","COQ_PAROI_D","COQ_CASQUETTE")}
for nom in ("SUP_032_01","SUP_032_02"):
    m=M[nom]; p,a=np.array(m["pivot"]),np.array(m["axe"])
    for sg in (1,-1):
        r=[]
        for d in range(0,63,2):
            S={("%s"%nom,k[1]):tourne(t,p,a,np.radians(-d*sg)) for k,t in K.items() if k[0]==nom and k[1].startswith("feuille")}
            n=0
            import io,contextlib; b=io.StringIO()
            with contextlib.redirect_stdout(b): g["rapport"](S,C,"")
            n=int(b.getvalue().split(" croisements")[0].split()[-1]); 
            if n: r.append((d,[l.split()[1] for l in b.getvalue().splitlines() if "/" in l and " x " in l][:3]))
        low=min(tourne(t,p,a,np.radians(-62*sg))[...,1].min() for k,t in K.items() if k[0]==nom and k[1].startswith("feuille"))
        print(nom,"sens",sg,"y bas a 62 : %.1f"%low,"angles qui touchent :",r[:6],len(r))
