"""part utile des boites des ilots, avant et apres redressement :  droit_mes.py <module>"""
import sys, os, numpy as np
sys.dont_write_bytecode=True; ICI=os.path.dirname(os.path.abspath(__file__)); C=os.path.join(ICI,"..","src","fuselage")
s=open(os.path.join(ICI,"sans_blender.py"),encoding="utf8").read(); s=s[:s.index('print("pieces() en')]
import sys as _s; s=s.replace("L = M.pieces()","E_=getattr(M,'QE',M); D_=E_.droit; E_.droit=lambda o,*a,**k: o; L = M.pieces(); E_.droit=D_"); exec(compile(s,os.path.join(ICI,"sans_blender.py"),"exec"))
import atlas as AT
def bilan(L):
    ab=au=0; R=[]; vus=set()
    for d in L:
        if d.get("atlas","D")!="Q" or not hasattr(d["p"],"data"): continue
        o=d["p"]; mi=o.get("miroir") if hasattr(o,"get") else None
        if mi and mi in vus or d.get("jumeau"): continue
        vus.add(mi); den=d.get("densite",1.0)**2; me=o.data; c=AT.coins(me); g=AT.ilots(c); lc=g[c["fl"]]; uv=c["uv"]; n=g.max()+1
        lo=np.full((n,2),1e18); hi=-lo
        for i in (0,1): np.minimum.at(lo[:,i],lc,uv[:,i]); np.maximum.at(hi[:,i],lc,uv[:,i])
        b=np.prod(hi-lo,axis=1)*den; a=np.bincount(g,c["au"],n)*den; ab+=b.sum(); au+=a.sum(); R+=[(b[i]-a[i],d["nom"],round(b[i]),round(a[i])) for i in range(n)]
    print("ilots %d aire %.0f boites %.0f part %.2f"%(len(R),au,ab,au/ab)); print(sorted(R,reverse=True)[:14])
bilan(L)
if 1:
    f=getattr(M,"droit",None) or M.QE.droit
    for d in L:
        if d.get("atlas","D")=="Q" and hasattr(d["p"],"data"): f(d["p"])
    bilan(L)
