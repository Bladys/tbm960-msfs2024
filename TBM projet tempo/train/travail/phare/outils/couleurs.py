# couleurs lues sur la photo (lineaires, rapportees au blanc de la levre) et dans le rendu, aux memes endroits de L
from compare import *
def lin(c): c=np.asarray(c,float)/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
Z={"platine haut":(-.02,1.70,.10),"platine sous WAT":(-.05,-.31,.07),"platine droite WAT":(.75,.02,.06),"platine gauche WAT":(-.86,.05,.04),"T de WAT":(.375,.0,.03),"W de WAT":(-.44,.10,.02),"platine bas":(0,-1.55,.05),"levre haut":(0,2.32,.03),"levre bas gauche":(-1.2,-1.98,.03),"joint haut":(0,2.10,.05),"bord optique bas":(.2,-1.245,.02)}
for n,(x,y,r) in Z.items():
    P,W_,H_=grille_L(x-r,y-r,x+r,y+r,120); a=lin(echant(P)).mean(0); b=lin(rendu(P,"face")).mean(0); print("%-20s photo %s  rendu %s"%(n,np.round(a,3),np.round(b,3)))
