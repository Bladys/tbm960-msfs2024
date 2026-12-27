# k73.py : contour bas du cône sur D-FBNV (bord bas de la zone sombre), comparé aux lois du bas du cône ; et recapitulatif des trois photos
import numpy as np, sys
from PIL import Image
from k66 import contour,J,E,cam
from k70 import coque_p
I=np.asarray(Image.open("../../recherche/empennage/photos/dfbnv_sep_orig.jpg").convert("L")).astype(float); K=I.shape[1]/J["ds"]["w"]
g=np.array([(310,1340),(390,1385),(480,1435),(570,1480),(650,1515),(740,1552),(830,1590),(1090,1655),(1170,1690),(1260,1735),(1430,1820)],float); g[:,0]=345+g[:,0]*1.037/9; g[:,1]=1060+(g[:,1]-1045)*1.037/9
R=[]
for x in range(372,600,2):
    y0=np.interp(x,g[:,0],g[:,1]) if x<g[-1,0] else g[-1,1]+(x-g[-1,0])*(g[-1,1]-g[-3,1])/(g[-1,0]-g[-3,0]); m=I[:,x-1:x+2].mean(1); ys=np.arange(int(y0)-9,int(y0)+10); d=np.array([m[y+2]+m[y+1]-m[y-1]-m[y-2] for y in ys]); i=int(np.argmax(d)); R.append((x,ys[i]+.5,d[i]))
R=np.array(R); f=np.polyfit(R[:,0],R[:,1],3,w=np.clip(R[:,2],0,60)); ok=np.abs(np.polyval(f,R[:,0])-R[:,1])<2.0; f=np.polyfit(R[ok,0],R[ok,1],4); print("points gardes",ok.sum(),"/",len(R)); print(R[::8].round(1).tolist())
th=np.radians(np.arange(120,181.5,1.5)); a=np.arange(-396,-355,1.0)
for nom,p in (("actuel",(2.25,-377,-392,2.25,0)),("n5 sans elargir",(5,-377,-392,2.2,0)),("ajuste",(4.63,-375.8,-392.2,2.17,.55))):
    C=contour("ds",lambda T,A:coque_p(T,A,p),a,th); o=[]
    for aa,t,u,v in C:
        if aa in (-358,-362,-366,-368,-371,-374,-377,-380,-382,-384,-386,-388,-390,-392,-394): o.append("%d:%.1f"%(aa,np.polyval(f,u*K)-v*K))
    print("%-16s ecart photo - modele (px, + = plus bas)"%nom," ".join(o))
