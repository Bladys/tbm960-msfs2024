from m_nez4 import *
from scipy.optimize import brentq
for REG,c in ((.15,1),(.4,1),(.15,-1),(.4,-1)):
    f=lambda x: np.r_[res(x,c,False,(0,0,1)), (x[:3]-[0,0,0 if c>0 else 5.2])*REG]          # rotations tenues proches de zero
    s=least_squares(f,[.4,.3,.5 if c>0 else 5.0,0,0,0,1.5,4.3],loss="soft_l1",diff_step=1e-4); x=s.x
    print("REG",REG,"porte",c,"rot %.2f %.2f %.2f"%tuple(x[:3]),"trans %.2f %.2f %.2f"%tuple(x[3:6]),"crete avant u %.2f..%.2f"%tuple(x[6:]))
    for k,v in res(x,c,True).items(): print("    %-9s"%k,np.round(v,1))
    for nom,pts,hs in (("crete",DAT[c]["cr"],(.40,.58,.72) if c>0 else (.64,.72,.80)),("pied",DAT[c]["pi"],(.14,))):
        for h in hs:
            out=[]
            for p in pts:
                g=lambda e: ligne(c,lambda b:uf(b)-e,h,np.linspace(0,42,30),[p],x)[0]
                es=np.linspace(-.5,4,46); G_=np.array([g(e) for e in es]); k=np.where(np.sign(G_[:-1])*np.sign(G_[1:])<0)[0]
                e=brentq(g,es[k[0]],es[k[0]+1]) if len(k) else np.nan
                if len(k):
                    Q=np.array([pj(c,uf(b)-e,h,b,x) for b in np.linspace(0,42,85)]); b=np.linspace(0,42,85)[np.argmin(np.linalg.norm(Q-np.array(p),axis=1))]
                else: b=np.nan
                out.append("%.2f@%.0f"%(e,b))
            print("   ",nom,"h %.2f : distance au bord libre @ b :"%h," ".join(out))
