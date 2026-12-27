import sys; sys.argv=['x','riat_cam2.npy']; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from riatpts import *
from scipy.ndimage import map_coordinates
I=R.bords.img('ri').mean(-1) if 'R' in globals() else __import__('bords').img('ri').mean(-1)
def bande(c0,c1,h=34,pas=14,seuil=None):
    """profil perpendiculaire a la bande sombre ; renvoie les 2 bords a mi-hauteur"""
    c0,c1=np.array(c0,float),np.array(c1,float); n=int(np.linalg.norm(c1-c0)//pas); t=(c1-c0)/np.linalg.norm(c1-c0); nr=np.array([t[1],-t[0]]); nr*=np.sign(nr[0]); d=np.arange(-h,h+.01,.5); g=[];r=[]
    for s in np.linspace(0,1,n+1):
        p=c0+s*(c1-c0); q=p-OFF+d[:,None]*nr; v=map_coordinates(I,[q[:,1],q[:,0]],order=1); k=int(np.argmin(np.convolve(v,np.ones(5)/5,'same')[6:-6]))+6
        m=v[k]; i=k; 
        ga=np.median(v[:10]); dr=np.median(v[-10:]); hg=(m+ga)/2; hd=(m+dr)/2
        i=k
        while i>0 and v[i]<hg: i-=1
        j=k
        while j<len(v)-1 and v[j]<hd: j+=1
        g.append(p+d[i]*nr); r.append(p+d[j]*nr)
    return np.array(g),np.array(r)
def droite(P,sg=None):
    Q=np.array([surf(p) for p in P]); y=abs(Q[:,1]); m=np.ones(len(y),bool)
    for _ in range(8): c=np.polyfit(y[m],Q[m,0],1); e=Q[:,0]-np.polyval(c,y); s=max(e[m].std(),.0015); m=abs(e)<2.5*s
    return c,e[m].std(),m.sum(),y.min(),y.max()
if __name__=='__main__':
    for nom,a,b in (('fente volet G int',(2675,2315),(2890,2675)),('fente volet G ext',(2536,2090),(2612,2220)),('fente volet G ext 2',(2360,1800),(2462,1975)),('fente volet D int',(3120,3030),(3270,3215)),('fente volet D ext',(3440,3440),(3475,3480)),('fente aileron G',(2140,1518),(2264,1738)),('fente aileron D',(3455,3525),(3525,3608)),('ligne tab G',(2275,1492),(2410,1700))):
        g,r=bande(a,b,h=16 if 'aileron' in nom or 'tab' in nom else 34)
        for lib,P in (('bord av',g),('bord ar',r)):
            c,s,n,y0,y1=droite(P); fr=[(np.polyval(c,y)-A.LE(y))/A.c(y) for y in (y0,y1)]; print('%-20s %s : bras = %.4f %+.4f y (sd %.1f mm, %d pts, y %.2f-%.2f) fractions %.3f %.3f'%(nom,lib,c[1],c[0],1000*s,n,y0,y1,*fr))
