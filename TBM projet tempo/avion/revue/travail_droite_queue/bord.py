import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); V=M.V; F=M.F; P=V[F]; c=P.mean(1)
al=None
def touche(y,a,cote=1,xmin=0):
    """x exterieur (premier contact en venant de l'exterieur) aux points (y,a)"""
    k=np.nonzero((c[:,0]*cote>xmin)&(P[:,:,1].max(1)>y.min())&(P[:,:,1].min(1)<y.max())&(P[:,:,2].max(1)>a.min())&(P[:,:,2].min(1)<a.max()))[0]; T=P[k]; x=np.full(len(y),-99.0); q=np.full(len(y),-1)
    A,B,C=T[:,0],T[:,1],T[:,2]; d=(B[:,1]-A[:,1])*(C[:,2]-A[:,2])-(B[:,2]-A[:,2])*(C[:,1]-A[:,1]); ok=np.abs(d)>1e-9; A,B,C,d,k=A[ok],B[ok],C[ok],d[ok],k[ok]
    for i in range(len(y)):
        u=((y[i]-A[:,1])*(C[:,2]-A[:,2])-(a[i]-A[:,2])*(C[:,1]-A[:,1]))/d; v=((B[:,1]-A[:,1])*(a[i]-A[:,2])-(B[:,2]-A[:,2])*(y[i]-A[:,1]))/d; m=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
        if m.any(): X=(A[m,0]+u[m]*(B[m,0]-A[m,0])+v[m]*(C[m,0]-A[m,0]))*cote; j=np.argmax(X); x[i]=X[j]; q[i]=k[m][j]
    return x,q
if __name__=="__main__":
    # tablier : ou le flanc rencontre le toit a a=-360.6 : profil x -> y vu du dessus, ici on balaye y et on lit x
    y=np.arange(26.2,27.6,.05); x,q=touche(y,np.full(len(y),-360.6),1); print("tablier a=-360.6 : y, x"); print([(round(float(u),2),round(float(w),2)) for u,w in zip(y,x)])
    # lisiere arriere du boudin de derive : cherche le bord par changement de couleur
    A_=tex("TBM960_EMPENNAGE","ALBD")
    ys=np.linspace(56,66,81); L=[]
    for yy in ys:
        # bord arriere approx : on balaye a de 6 po autour
        a0=-324.6-(yy-55.0)*.9375; a=np.arange(a0+4,a0-4,-.02); x,q=touche(np.full(len(a),yy),a,1,.3); uv=np.zeros((len(a),2)); 
        for i,t in enumerate(q):
            if t>=0:
                p0,p1,p2=P[t]; d=(p1[1]-p0[1])*(p2[2]-p0[2])-(p1[2]-p0[2])*(p2[1]-p0[1]); u=((yy-p0[1])*(p2[2]-p0[2])-(a[i]-p0[2])*(p2[1]-p0[1]))/d; v=((p1[1]-p0[1])*(a[i]-p0[2])-(p1[2]-p0[2])*(yy-p0[1]))/d; uv[i]=M.UV[F[t]].T@np.array([1-u-v,u,v])
        col=lire(A_,uv)[:,:3].max(1); noir=col<.2; j=np.nonzero(noir[:-1]&~noir[1:])[0]
        if len(j)==0: L.append((yy,np.nan,np.nan)); continue
        j=j[-1]; saut=x[max(0,j-6):j+1].max()-x[j+3]; L.append((yy,a[j],saut))
    L=np.array(L); print("lisiere arriere du boudin, saillie (po) au-dessus de la peau par y :"); print(np.round(L[:,2],3).tolist()); print("bord a :",np.round(L[::8,1],2).tolist())
