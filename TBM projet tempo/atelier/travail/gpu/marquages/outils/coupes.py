import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from series import *
im=source(); V=encre(im); C=sorted([c for c in contours(V,140.0) if abs(aire(c))>400],key=lambda c:c[:,0].min())
N="G P Pt U T B Bt2 Bt1 M S E R Rt I E2 S2".split(); L=dict(zip(N,C))
PENTE=-.0068
def redresse(c): return np.stack([c[:,0]-PENTE*0, c[:,1]-PENTE*(c[:,0]-900)],1)      # ligne de base horizontale
def coupe(P,axe,val):
    a=P[:,1-axe]; Q=np.roll(P,-1,0); b=Q[:,1-axe]; k=np.where((a-val)*(b-val)<0)[0]; t=(val-a[k])/(b[k]-a[k]); return sorted((P[k,axe]+t*(Q[k,axe]-P[k,axe])).tolist())
if __name__=="__main__":
    for n in N:
        P=redresse(L[n]); y0,y1=P[:,1].min(),P[:,1].max(); print("%-3s x %.0f..%.0f y %.0f..%.0f"%(n,P[:,0].min(),P[:,0].max(),y0,y1))
        if n in("Pt","Bt1","Bt2","Rt"): 
            ym=(y0+y1)/2; print("     x a mi-hauteur",np.round(coupe(P,0,ym),0)); continue
        # v = 0 a la ligne de base (600), 1 en haut (104)
        print("     coupes h :", "  ".join("v%.2f:%s"%(v,"/".join("%.0f"%q for q in coupe(P,0,600-496*v))) for v in (.06,.15,.3,.4,.5,.62,.75,.85,.94)))
        xs=np.linspace(P[:,0].min(),P[:,0].max(),9)[1:-1]; print("     coupes v :", "  ".join("x%.0f:%s"%(x,"/".join("%.0f"%q for q in coupe(P,1,x))) for x in xs))
