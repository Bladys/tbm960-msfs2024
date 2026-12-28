# vue_photo.py <projet/> <sortie.jpg> <groupes,> [x0,y0,x1,y1 en points photo] [echelle] : notre porte avec EXACTEMENT la camera de la photo du vrai 960 (cale3_0.npy) ; a gauche la photo, a droite nous
import sys, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR,SO,GR=sys.argv[1],sys.argv[2],sys.argv[3].split(","); BO=tuple(map(float,sys.argv[4].split(","))) if len(sys.argv)>4 else (0,310,1000,2280); E=float(sys.argv[5]) if len(sys.argv)>5 else .6; sys.path[:0]=[T+"refonte/exterieur/travail",T+"refonte/porte6/src"]; sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene, rend, camera
from PIL import Image
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
w=np.load(T+"refonte/retours_copie8/porte/cale3_0.npy"); R=rot(w[:3]); cx,cy,f=w[7],w[8],w[6]; dx=max(cx-BO[0],BO[2]-cx); dy=max(cy-BO[1],BO[3]-cy)
S=Scene(GR,{},livree=None,niveau=0,dossier=PR+"model",q=2048); K=camera(w[3:6]*.0254,R[2],R[0],dy/f); L,H=int(2*dx*E),int(2*dy*E); im=rend(S,K,L,H,None,soleil=(-.6,.7,-.3),mode="jeu",ombres=False)[0]
b=lambda x,y:((x-cx)*E+L/2,(y-cy)*E+H/2); c=im.crop(tuple(int(v) for v in b(BO[0],BO[1])+b(BO[2],BO[3]))); ph=Image.open(T+"refonte/retours_copie8/photos/p14.jpg").convert("RGB").crop(tuple(int(v) for v in BO)).resize(c.size,Image.LANCZOS); o=Image.new("RGB",(c.width*2+6,c.height)); o.paste(ph,(0,0)); o.paste(c,(c.width+6,0)); o.save(SO,quality=90); print(o.size)
