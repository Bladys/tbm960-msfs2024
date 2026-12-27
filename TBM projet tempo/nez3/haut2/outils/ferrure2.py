from v28 import *
pj,C,c=vue("28kembv"); M0=K.etat(0,None,0,0)["PORTE_D"]; inv=np.linalg.inv(M0); f=lambda m,p:(m@np.r_[p,1.0])[:3]
q=np.array(K.accroche(-1),float); o=f(inv,q); print("axe chape trappe ouverte",np.round(o,2),"z1",[(k,np.round(CAMS[k][0](o)[0])) for k in CAMS],"28kemb",np.round(pj(o)[0]))
lev=np.array(K.bout_manivelle(-1,0)); print("bout du levier",np.round(lev,2),"z1",[(k,np.round(CAMS[k][0](lev)[0])) for k in CAMS],"28kemb",np.round(pj(lev)[0]))
for du,dv,da in ((.5,0,0),(0,.5,0),(0,0,1.0)):
    b=K.BIELLE_PORTE[-1]; K.BIELLE_PORTE[-1]=dict(u=b["u"]+du,v=b["v"]+dv); w=f(inv,np.array(K.accroche(-1),float)+(0,0,da)); K.BIELLE_PORTE[-1]=b; print("  du dv da",du,dv,da,[(k,np.round(CAMS[k][0](w)[0]-CAMS[k][0](o)[0])) for k in ("j7","j9")],"28",np.round(pj(w)[0]-pj(o)[0]))
q=C_; print({k:(v.get("size") if isinstance(v,dict) else 0) for k,v in C_.items()})
for v in ("3l95vt","q49cpv","ydy4d3","wg3kyn","hx0frf","ia07gt","lksn93","6prd11","7b222a"):
    try:
        p2,C2,c2=vue(v); u=p2(o)[0]; print(v,"camera",np.round(C2,0),"axe chape px",np.round(u),"levier",np.round(p2(lev)[0]),"braquage",c2.get("braquage"),V_[v].get("fichier"))
    except Exception as e: print(v,e)
