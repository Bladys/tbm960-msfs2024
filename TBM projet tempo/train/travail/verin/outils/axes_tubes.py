# axes reels des trois tubes, dans le repere de l'anneau : centres des bandes blanches releves en travers dans chaque vue, puis droite 3D au mieux
import sys,math,json; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/outils")
import repere_anneau as A, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares
W=A.W; IM={}
for v in A.J["poses"]:
    i=int(v[2])-1; o=((i%2)*950,(i//2)*712); im=Image.open(W+"/bas/mount_%s.jpg"%v[:2]).convert("RGB").crop((o[0],o[1],o[0]+950,o[1]+712))
    if v[:2]=="lh": im=im.transpose(Image.FLIP_LEFT_RIGHT)
    IM[v]=gaussian_filter(np.asarray(im,float).min(2),.8)
P={k:A.loc(p) for k,p in A.PT.items()}; bout=dict(A=(P["AP"]+P["AQ"])/2,B=P["B"],C=P["C"]); G=lambda q:A.glob(q)
def releve(v,a,b,s0,s1,large=26,seuil=185,rmin=7,rmax=26):
    out=[]
    for s in np.arange(s0,s1,.02):
        q=a+(b-a)*s; u=A.pj(v,G(np.array([q,q+(b-a)*.01])),False)
        if v.startswith("lh"): u[:,0]=950-u[:,0]; u[:,0]=950-u[:,0]
        d=u[1]-u[0]; d/=np.linalg.norm(d); n=np.array([-d[1],d[0]]); t=np.arange(-large,large+.01,.25); X=u[0]+t[:,None]*n
        if X.min()<2 or X[:,0].max()>947 or X[:,1].max()>709: continue
        z=map_coordinates(IM[v],[X[:,1],X[:,0]],order=1); ok=z>seuil; i0=np.argmin(np.abs(t)+1000*(~ok))
        if not ok[i0]: continue
        i=i0
        while i>0 and ok[i-1]: i-=1
        j=i0
        while j<len(t)-1 and ok[j+1]: j+=1
        l=t[j]-t[i]
        if i==0 or j==len(t)-1 or l<rmin or l>rmax: continue
        out.append((s,*(u[0]+n*(t[i]+t[j])/2),l))
    return np.array(out)
def droite(nom,vues,s0,s1,a0=None):
    a=np.zeros(3) if a0 is None else np.array(a0,float); b=bout[nom]
    for tour in range(4):
        M={v:releve(v,a,b,s0,s1) for v in vues}; M={v:m for v,m in M.items() if len(m)>6}
        def res(x,brut=False):
            p,q=np.r_[x[0],x[1],a[2]] if False else x[:3],x[3:6]; r=[]
            for v,m in M.items():
                U=A.pj(v,G(np.array([p,q])),False); 
                if v.startswith("lh"): pass
                T=A.pj(v,G(p+(q-p)*np.linspace(-.1,1.1,60)[:,None]),False)
                # distance de chaque centre a la courbe projetee
                for _,x_,y_,_l in m:
                    k=np.argmin(np.hypot(T[:,0]-x_,T[:,1]-y_)); k=min(max(k,1),58); e=T[k+1]-T[k-1]; e/=np.linalg.norm(e); r.append((x_-T[k,0])*-e[1]+(y_-T[k,1])*e[0])
            return np.r_[r,(q-b)*.3,((p-a)@((b-a)/np.linalg.norm(b-a)))*5]
        s=least_squares(res,np.r_[a+(b-a)*.12,b],loss="soft_l1",f_scale=1.0); p,q=s.x[:3],s.x[3:6]; d=(q-p)/np.linalg.norm(q-p); a=p-d*((p-0)@d)
        a=p+(a-p) if tour<3 else a
    n=len(s.fun)-4; print(nom,"vues",{v:len(m) for v,m in M.items()},"ecart median %.2f px"%np.median(np.abs(s.fun[:n]))); print("   direction",np.round(d,3),"point le plus proche du centre de l'anneau",np.round(a,2)); 
    for z in (-.6,-1.15,-2.22) if nom!="C" else (.6,1.15,1.7): t=(z-a[2])/d[2]; print("      a z=%.2f : x %.2f y %.2f"%(z,*(a+d*t)[:2]))
    return a,d
if __name__=="__main__":
    droite("B",["lh1","lh3","lh4","lh2","rh1","rh2","rh3","rh4"],.25,.9)
    droite("C",["lh1","lh3","lh4","rh1","rh2","rh3"],.25,.85)
    droite("A",["lh2","lh3","lh4","rh1","rh2","rh4"],.2,.6,a0=(.3,1.2,-2.2))
