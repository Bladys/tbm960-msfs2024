# k72.py : contour bas du cône sur RIAT (crête du liseré clair, colonne par colonne) comparé aux lois du bas du cône
import numpy as np
from PIL import Image
from k66 import contour,J,E
from k70 import coque_p
I=np.asarray(Image.open("../../recherche/empennage/photos/riat19_orig.jpg").convert("L")).astype(float); K=I.shape[1]/J["ri"]["w"]
g=np.array([(0,1005),(290,905),(480,828),(730,740),(960,650),(1160,575),(1450,478),(1600,420)])*1.037/6+[4900,2170]
R=[]
for x in range(4905,5180,3):
    y0=np.interp(x,g[:,0],g[:,1]); m=I[:,x-2:x+3].mean(1); m=np.convolve(m,[.25,.5,.25],"same"); ys=np.arange(int(y0)-8,int(y0)+9); r=np.array([m[y]-.5*(m[y-4]+m[y+4]) for y in ys]); i=int(np.argmax(r)); R.append((x,ys[i],r[i]))
R=np.array(R); f=np.polyfit(R[:,0],R[:,1],3,w=np.clip(R[:,2],0,5)); ok=np.abs(np.polyval(f,R[:,0])-R[:,1])<2.0; f=np.polyfit(R[ok,0],R[ok,1],4); print("points gardes",ok.sum(),"/",len(R)); CR=R[ok][:,:2]
th=np.radians(np.arange(-181,-120,1.5)); a=np.arange(-394,-366,1.0)
for nom,p in (("actuel",(2.25,-377,-392,2.25,0)),("n5 sans elargir",(5,-377,-392,2.2,0)),("n5 +.3",(5,-377,-392,2.2,.3)),("ajuste",(4.63,-375.8,-392.2,2.17,.55))):
    C=contour("ri",lambda T,A:coque_p(T,A,p),a,th); o=[]
    for aa,t,u,v in C:
        if aa in (-368,-371,-374,-377,-380,-382,-384,-386,-388,-390,-392,-394): o.append("%d:%.1f"%(aa,np.polyval(f,u*K)-v*K))
    print("%-16s ecart photo - modele (px, + = plus bas)"%nom," ".join(o))
