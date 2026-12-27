# saillie de la languette, au pixel : silhouette contre la glace, par rapport a la droite du bord de l'ouverture au-dessus d'elle
import numpy as np; from PIL import Image
Q="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/"; N="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/refs/video_n1253c/"
def bord(im,xs,y0,y1,test):
    "premier pixel de garniture en montant depuis la glace, colonne par colonne"
    a=np.asarray(Image.open(im).convert("RGB")).astype(float); r=[]
    for x in xs:
        c=a[y0:y1,x]; g=test(c); k=np.flatnonzero(g); r.append(y0+k.max() if len(k) else np.nan)
    return np.array(r,float)
def mes(nom,xs,y,droite,haut,larg_pts,obl):
    p=np.polyfit(xs[(xs>=droite[0])&(xs<=droite[1])],y[(xs>=droite[0])&(xs<=droite[1])],1); n=1/np.hypot(1,p[0]); d=(y-np.polyval(p,xs))*n; k=(xs>=haut[0])&(xs<=haut[1]); s=np.nanmax(d[k]); L=np.mean([abs(np.polyval(p,a)-b)*n for a,b in larg_pts]); O=np.hypot(obl[0][0]-obl[1][0],obl[0][1]-obl[1][1]) if obl else np.nan
    print("%-22s saillie %5.1f px (x=%d) ; montant %5.1f px ; rapport %.2f ; bord oblique %5.0f px ; %.1f %%"%(nom,s,xs[k][np.nanargmax(d[k])],L,s/L,O,100*s/O))
g=lambda c:(c[:,0]-c[:,2]>14)&(c.sum(1)<345)|(c.sum(1)<150)
if __name__=="__main__":
    import sys
    xs=np.arange(300,960)
    for n,f in(("0 h 23",Q+"w/n2/v24.jpg"),("reprise",Q+"r2/n/v24.jpg")):
        y=bord(f,xs,120,640,g); print(n,[(int(x),float(v)) for x,v in zip(xs[::30],y[::30])]); mes(n,xs,y,(330,500),(540,720),[(600,166),(700,232),(800,302)],((292,150),(948,628)))
