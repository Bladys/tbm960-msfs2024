# -*- coding: utf-8 -*-
"""Tout a la fois : camera de 3l95vt, angles des portes, section des deux portes et vignette de rapport connu."""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()):
    from m_global4 import L, R_, CO, ONG, BN, BF, dist, K
    from m_vign import *
NM=["vp","bc","vf","bf","uh"]+["xe%g"%b for b in BN]+["xf%g"%b for b in BF]+["dxL","dyL","dxR","dyR","u0","b0","e"]
Z0=np.array([.72,1.8,.14,1.1,1.72]+[1.4,1.4,1.6,1.7,1.72]+[.95,.9,.75]+[0,0,0,0,2.2,1.8,.0021]); XS=np.r_[.1,.4,.05,.3,.3,.2*np.ones(8),2,2,2,2,.1,.2,.0003]
xc=lambda b:K.x_charniere(-45.05-np.asarray(b))
def modele(q,fixe):
    x=q[:9]; z=q[9:].copy()
    for k,v in fixe.items(): z[NM.index(k)]=v
    y=dict(zip(NM,z)); d={1:np.array([y["dxL"],y["dyL"]]),-1:np.array([y["dxR"],y["dyR"]])}; th={1:x[7],-1:x[8]}
    def P(c,u,v,b): w=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float),np.asarray(b,float)); return np.array([pjc(pt3(c,uu,vv,bb,th[c]),x)[0] for uu,vv,bb in zip(*(t.ravel() for t in w))])+d[c]
    return x,y,P
def residu(q,sig,rap,fixe,detail=False):
    x,y,P=modele(q,fixe); g=res(x,True,0.0); r={k:v/np.sqrt(len(v))*(.4 if k.startswith("pin") else 1.) for k,v in g.items() if k!="reg"}
    xe=lambda b:np.interp(b,BN,[y["xe%g"%t] for t in BN]); xf=lambda b:np.interp(b,BF,[y["xf%g"%t] for t in BF]); U=np.linspace(1.7,4.4,4); B=np.array([1.7,3,4.5,6,8,10,12,14,16,18,21,24,28,32.])
    for c,D_ in ((1,L),(-1,R_)):
        n="G " if c>0 else "D "; o=dict(avant=P(c,U,.085,0*U),libre=P(c,xc(B-1.7)-.03,.085,B-1.7),crete=P(c,U,y["vp"],0*U+y["bc"]),arete=P(c,xc(B)-xe(B),y["vp"],B),pied=P(c,xc(B-.7)-xf(B-.7),y["vf"],B-.7),pieda=P(c,U,y["vf"],0*U+y["bf"]))
        if c<0: o["haut"]=P(c,0*B+y["uh"],y["vp"],B)
        for k,Q_ in D_.items(): r[n+k]=dist(Q_,o[k])/np.sqrt(len(Q_))
        r[n+"coin"]=(P(c,xc(y["bc"])-xe(y["bc"]),y["vp"],y["bc"])[0]-CO[c])*.7
        r[n+"coinh"]=(P(c,y["uh"],y["vp"],y["bc"])[0]-np.array(DAT[c]["M"]["ch"],float))*.5
    for k,((X,Y),p,sg) in VIG.items():
        w=(P(-1,y["u0"]+Y*y["e"],y["vp"],y["b0"]+X*y["e"]*rap)[0]-np.array(p,float))/sg; r["v_"+k]=w*.7
    s=sig; r["reg"]=np.r_[x[:3]/s[0],x[3:6]/s[1],x[6]/s[2],(x[7]-86.6)/3,(x[8]-75.7)/3,np.array([y["dxL"],y["dyL"],y["dxR"],y["dyR"]])/2.,(y["vp"]-.72)/.08,(y["vf"]-.13)/.03,np.diff([y["xe%g"%t] for t in BN],2)/.35]
    return r if detail else np.concatenate(list(r.values()))
def cale(sig,rap,fixe,x0=xr):
    s=least_squares(lambda q:residu(q,sig,rap,fixe),np.r_[x0,Z0],x_scale=np.r_[1,1,1,1,1,1,.05,1,1,XS],diff_step=1e-4,loss="soft_l1",max_nfev=60); return s.cost,s.x,residu(s.x,sig,rap,fixe,True)
if __name__=="__main__":
    for nom,sig,rap,fx in (("camera fine tenue, rapport libre .8",(.05,.05,.002),.8,{}),("larges, 1,33",(3.,4.,.10),1.,{}),("larges, 1,33, plateau .66",(3.,4.,.10),1.,dict(vp=.66)),("larges, 1,33, plateau .78",(3.,4.,.10),1.,dict(vp=.78)),("larges, 1,33, plateau .85",(3.,4.,.10),1.,dict(vp=.85))):
        c,q,r=cale(sig,rap,fx); x,y,P=modele(q,fx); print("== %s : cout %.1f | rot %s trans %s focale %+.2f portes %.1f %.1f"%(nom,c,np.round(x[:3],1),np.round(x[3:6],1),x[6],x[7],x[8])); print("   "+" ".join("%s=%.2f"%(k,v) for k,v in y.items() if k!="e")+" | vignette %.2f x %.2f"%((LF+60)*y["e"]*rap,(HF+60)*y["e"]))
        print("   "+" ; ".join("%s %.1f"%(k,np.sqrt(np.sum(v**2))) for k,v in r.items()),flush=True)
        if nom=="larges, 1,33": json.dump(q.tolist(),open("m_tout.json","w"))
