# contour noir de la vraie fente sur la photo F-HAHF pleine definition -> (t, d) au bord cote glace (h 0) et cote levre (h 13)
import sys, io, contextlib, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]
with contextlib.redirect_stdout(io.StringIO()): import tri_pli as T
from tri_pli import cherche, wf; from PIL import Image; from scipy.ndimage import label, gaussian_filter
F=Image.open("refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg").convert("L"); k=F.width/1449; x0,y0=int(395*k),int(640*k); A=gaussian_filter(np.asarray(F).astype(float)[y0:int(780*k),x0:int(480*k)],2); 
s=36; L,n=label(A<s); c=L[int((715-640)*k),int((440-395)*k)]; M=L==c; print("tache",c,M.sum(),"seuil",s,"gris au centre",A[int((715-640)*k),int((440-395)*k)])
ys=np.flatnonzero(M.any(1)); print("haut",(ys[0]+y0)/k,"bas",(ys[-1]+y0)/k)
for y in np.linspace(ys[0]+2,ys[-1]-2,17).astype(int):
    xs=np.flatnonzero(M[y]); a,b=((xs[0]+x0)/k,(y+y0)/k),((xs[-1]+x0)/k,(y+y0)/k); g=cherche(wf,np.array(a),0,(50,60)); l=cherche(wf,np.array(b),12,(50,50)); print("y %.1f  glace px %.1f t %5.1f d %4.1f | levre px %.1f  h12 t %5.1f d %4.1f"%(a[1],a[0],*g,b[0],*l))
