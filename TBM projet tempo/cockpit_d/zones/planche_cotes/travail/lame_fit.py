# lame_fit.py : silhouette de la lame modelisee contre les bords releves sur la photo E
import sys; sys.dont_write_bytecode=True
from socle_neuf import *
_a=sys.argv; sys.argv=['apercu.py']; import apercu; sys.argv=_a
import sur
from scipy.ndimage import gaussian_filter1d, map_coordinates
pr,c0,ph=sur.camera("E"); G=ph.mean(2); F=lambda X,Y:np.array([2090+X*2770/2576/3.6,2468+Y*2770/2576/3.6])
def passage(a,b,signe,s=2.0,n=400):
    t=np.linspace(0,1,n); X=a[0]+(b[0]-a[0])*t; Y=a[1]+(b[1]-a[1])*t; v=gaussian_filter1d(map_coordinates(G,[Y-.5,X-.5],order=1),s*n/np.hypot(*(np.array(b)-a))/2); g=np.gradient(v)*signe; i=int(np.argmax(g)); return np.array([X[i],Y[i]])
def silhouette(V,F_):                                      # contour exterieur : union des triangles, balayage par ligne et par colonne
    T=np.array([(f[0],f[i],f[i+1]) for f in F_ for i in range(1,len(f)-1)]); p=pr(sur.monde("frein",V)); return p,T
def extreme(p,T,axe,val,sens):                             # extremum de l'autre coordonnee le long de la droite axe = val
    A=p[T]; m=(A[...,axe].min(1)<=val)&(A[...,axe].max(1)>=val); out=[]
    for t in A[m]:
        for i in range(3):
            a,b=t[i],t[(i+1)%3]
            if (a[axe]-val)*(b[axe]-val)<=0 and a[axe]!=b[axe]: k=(val-a[axe])/(b[axe]-a[axe]); out.append(a[1-axe]+(b[1-axe]-a[1-axe])*k)
    return (max if sens>0 else min)(out) if out else np.nan
if __name__=="__main__":
    m=module(json.loads(sys.argv[1]) if len(sys.argv)>1 else {}); h=m.frein().haut["MOBILE"]; V=np.asarray(h.v,float); lame=V[:,2]>17.6; keep=[f for f in h.f if all(lame[i] for i in f)]; p,T=silhouette(V,keep)
    print("bord avant : photo - modele, en mm le long de Z"); print([ (round(float((lambda q:(q[1]-2593)/-5.88)(passage(F(790,y),F(900,y),1))),1), round(float((passage(F(790,y),F(900,y),1)[0]-extreme(p,T,1,F(0,y)[1],1))/4.11),2)) for y in (270,300,360,420,480,540,600,640,660,680,695)])
    print("bord arriere : photo - modele, en mm le long de Z"); print([(round((F(0,y)[1]-2593)/-5.88,1),round(float((passage(F(630,y),F(690,y),-1)[0]-extreme(p,T,1,F(0,y)[1],-1))/4.11),2)) for y in (650,660,670,680,690,700,710,720)])
    print("dessous : photo - modele, en mm le long de Y (positif : photo plus haut)"); print([(x,round(float((passage(F(x,700),F(x,770),1)[1]-extreme(p,T,0,F(x,0)[0],1))/-5.88),2)) for x in (670,690,710,730,750,770,790,805,815)])
