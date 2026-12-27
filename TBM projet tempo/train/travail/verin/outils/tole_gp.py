# coins de la tole de recentrage d'apres les deux gros plans : rayons des deux cameras, point le plus proche, ecart ; puis ce que donne mon modele aux memes endroits. Repere T
import sys, json, math
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import numpy as np
import cotes_train as K
S=json.load(open(W+"/train/travail/verin/cale_gp.json")); H2T=np.array(K.H2T); T2H=np.array(K.T2H)
def rayon(v,p): g=S[v]; R=np.array(g["R"]); c=-R.T@np.array(g["t"]); d=R.T@np.array([(p[0]-475)/g["f"],(p[1]-356)/g["f"],1.0]); return c,d/np.linalg.norm(d)
def proj(v,P): g=S[v]; p=np.array(g["R"])@P+np.array(g["t"]); return np.array([g["f"]*p[0]/p[2]+475,g["f"]*p[1]/p[2]+356])
def tri(a,b):
    (c1,d1),(c2,d2)=rayon("rh",a),rayon("lh",b); A=np.stack([d1,-d2],1); s=np.linalg.lstsq(A,c2-c1,rcond=None)[0]; p,q=c1+s[0]*d1,c2+s[1]*d2; return (p+q)/2,np.linalg.norm(p-q)
L={"coin arriere libre":((730,455),(707,476)),"pointe avant libre":((862,598),(857,533)),"depart du pli (encoche)":((607,415),(588,459)),"bout avant du pli":((713,548),(688,497)),"bas de l'ame pres de l'anneau":((602,505),(580,535)),"angle de la patte C":((635,397),(614,424))}
for k,(a,b) in L.items(): p,e=tri(a,b); h=(T2H@np.r_[p,1])[:3]; print("%-32s T %s  H %s  ecart des rayons %.2f"%(k,np.round(p,2),np.round(h,2),e))
print("a X impose (plan de l'ame X = 6,65), d'apres RH puis LH :")
for k,(a,b) in L.items():
    for v,p in (("rh",a),("lh",b)): c,d=rayon(v,p); s=(6.65-c[0])/d[0]; q=c+s*d; h=(T2H@np.r_[q,1])[:3]; print("   %-32s %s T %s H %s"%(k,v,np.round(q,2),np.round(h,2)))
p,d=np.array([6.70,-20.40,-50.20]),np.array([0,.1339,.9910]); hd=lambda q: (H2T@np.r_[q,1])[:3]
print("modele : pli arriere T",np.round(hd(p),2),"pli avant T",np.round(hd(p+d*1.4935),2),"bord libre arriere",np.round(hd(p+[-3.5,0,0]),2),"avant",np.round(hd(p+d*1.4935+[-3.5,0,0]),2)); print("direction du pli dans T",np.round(H2T[:3,:3]@d,3))
for k,q in (("pli arriere",p),("pli avant",p+d*1.4935),("libre arriere",p+[-3.5,0,0]),("libre avant",p+d*1.4935+[-3.5,0,0])): print("   modele %-14s px rh %s lh %s"%(k,np.round(proj("rh",hd(q)),0),np.round(proj("lh",hd(q)),0)))
print("K coude, pointe T",np.round(hd([6.7,-20.37,-49.0]),2),np.round(hd([6.7,-20.11,-47.26]),2))
print("\nlecture corrigee : le pli est l'arete du haut ; bord libre a X suppose")
P=dict(pli_ar=((607,415),(588,459)),pli_av=((732,457),(707,476)),libre_av=((862,600),(856,540)),libre_ar=((712,550),None))
for k in ("pli_ar","pli_av"):
    for v,p in zip(("rh","lh"),P[k]): c,d=rayon(v,p); q=c+(6.65-c[0])/d[0]*d; print("  %-9s %s a X 6.65 : T %s"%(k,v,np.round(q,2)))
for X_ in (2.6,2.9,3.2,3.5,3.8):
    for k in ("libre_av","libre_ar"):
        for v,p in zip(("rh","lh"),P[k]):
            if p: c,d=rayon(v,p); q=c+(X_-c[0])/d[0]*d; h=(T2H@np.r_[q,1])[:3]; print("  %-9s %s a X %.1f : T %s H %s"%(k,v,X_,np.round(q,2),np.round(h,2)))
