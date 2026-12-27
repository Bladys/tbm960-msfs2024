# marche entre les trappes fermees et la peau autour : cotes, avant, arriere ; prolongement lineaire de chaque cote jusqu'au milieu du jour
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/outils"); sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/src")
from coupe import *
import cotes_train as K
from peau_ventre import y_peau
A_=sys.argv[sys.argv.index("--")+1:]; L=charge(W+"t/%s.npz"%A_[0]); N=charge(W+"t/%s.npz"%A_[1]); M=K.etat(0,None,0,0)
def monde(n): c,t,os_=L[n][:3]; m=M[os_]; return c@m[:3,:3].T+m[:3,3],t
def coupe_bas(c,t,axe,val,lo,hi):
    S=coupe(c,t,axe,val); u=2 if axe==0 else 0
    if not len(S): return None
    def f(s):
        a,b=S[:,0,u],S[:,1,u]; k=((a-s)*(b-s)<=0)&(abs(a-b)>1e-9); w=(s-a[k])/(b[k]-a[k]); y=S[k,0,1]+w*(S[k,1,1]-S[k,0,1]); return y.min() if len(y) else np.nan
    return f,S[:,:,u].min(),S[:,:,u].max()
fix=[N[n][:2] for n in ("CAPOT_INF","VENTRE_ARRIERE","VIROLE_AR") if n in N]
def lis(g,x0,d): y1,y2=g(x0+.12*d),g(x0+.42*d); return y1-(y2-y1)*.12/.30          # valeur prolongee au bord x0
print("extent des trappes fermees :",[(n,np.round(monde(n)[0].min(0),2),np.round(monde(n)[0].max(0),2)) for n in ("TRAPPE_PORTE_G","TRAPPE_PORTE_D")])
R=[]
for n,s in (("TRAPPE_PORTE_G",1),("TRAPPE_PORTE_D",-1)):
    c,t=monde(n)
    for a in np.arange(-91,-45,2.0):
        p=coupe_bas(c,t,2,a,0,0)
        if not p: continue
        g,x0,x1=p; e=x1 if s>0 else x0; yp=lis(g,e,-s); y_=[]
        for cc,tt in fix:
            q=coupe_bas(cc,tt,2,a,0,0)
            if q and np.isfinite(q[0](e+s*.45)): y_.append(q[0](e+s*.45))
        th=y_peau(e-s*.12,a); R.append((n,a,yp,g(e-s*.12)-th)); print(n[-1],"a %.0f bord x %.2f porte y %.3f | porte - peau theorique : bord %.3f milieu %.3f axe %.3f | peau voisine (e+0,45) - peau theorique %s"%(a,e,yp,g(e-s*.12)-th,g(s*3.0)-y_peau(s*3.0,a),g(s*.3)-y_peau(s*.3,a),np.round([min(y_)-y_peau(e+s*.45,a)] if y_ else [],3)))
