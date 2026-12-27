# face.py : vue de face officielle (2400 x 1350) : silhouettes du plan, comparees au modele (camera dans le plan de symetrie)
import sys, numpy as np; sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
from PIL import Image
from scipy.ndimage import gaussian_filter1d
import mouv_fus_empennage as M
I=np.asarray(Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/antennes/img/site_face.jpg").convert("RGB")).astype(float).mean(-1)
def bord(u,v0,v1,sens):
    """transition : sens = -1 clair -> sombre en descendant, +1 sombre -> clair ; interpolation sous-pixel"""
    c=gaussian_filter1d(I[:,int(u)],.8); g=np.diff(c)[v0:v1]*sens; i=int(np.argmax(g)); return v0+i+.5,g[i]
def releve(cote):
    us=np.arange(852,1060,8) if cote>0 else np.arange(1310,1502,8); O=[]
    for u in us:
        x=abs(u-1177.5)/3.61; vc=690-3.61*.114*x*1.0
        c=I[int(vc)-30:int(vc)+40,int(u)]; v0=int(vc)-30
        # haut : premiere baisse sous 247 ; bord sombre du boudin : baisse la plus forte ; bas : remontee la plus forte
        g=np.diff(gaussian_filter1d(c,.7)); h=np.where(c<249)[0]; O.append((u,v0+(h[0] if len(h) else np.nan),v0+int(np.argmin(g))+.5,v0+int(np.argmax(g))+.5))
    return np.array(O)
if __name__=="__main__":
    for c in (1,-1):
        O=releve(c); print(np.round(O[::3],1).tolist())
        for k,n in ((1,"haut"),(2,"boudin haut"),(3,"bas")):
            g=np.isfinite(O[:,k]); p=np.polyfit(O[g,0],O[g,k],1)
            for _ in range(4): r=np.abs(O[:,k]-np.polyval(p,O[:,0])); g=np.isfinite(r)&(r<max(1.2,2*np.nanmedian(r))); p=np.polyfit(O[g,0],O[g,k],1)
            print("cote",c,n,"pente %.4f"%abs(p[0]),"n",g.sum())
    x=np.linspace(35,90,12); t=lambda c:np.array([ (lambda a: (np.max if c>0 else np.min)(M.y_plan(np.full(200,q),a,c)))(np.linspace(float(M.ba_plan(q)),float(M.levre_bas(q)),200)) for q in x])
    print("modele : pente haut %.4f, bas %.4f, BA %.4f"%(np.polyfit(x,t(1),1)[0],np.polyfit(x,t(-1),1)[0],.1015),"epaisseur en x=35, 90 :",np.round((t(1)-t(-1))[[0,-1]],2))
