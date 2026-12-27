# profils de luminance a travers le bord arriere de l'aerofrein gauche (vue DGA 5), moyennes le long de la ligne
import numpy as np, sys
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert("RGB"),float)
from scipy.ndimage import map_coordinates
def samp(x,y): return np.array([map_coordinates(im[:,:,k],[y,x],order=1) for k in range(3)])
# ligne sombre : passe par (712,1484.5) et (1026,1370.5) environ
def yl(x): return 1484.5+(x-712)*(1370.5-1484.5)/(1026-712)
sl=(1370.5-1484.5)/(1026-712)
print("pente",sl)
for x0 in range(720,1021,25):
    t=np.arange(-8,9)
    prof=[]
    for d in np.arange(-10,16,.5):
        x=x0+t; y=yl(x)+d; prof.append(samp(x,y).mean(1))
    prof=np.array(prof); L=prof.mean(1); d=np.arange(-10,16,.5)
    # transitions
    hi=np.median(L[:8]); k0=np.argmin(L); lo=L[k0]
    e=np.interp(-(hi+lo)/2,-L[:k0+1],d[:k0+1])
    # palier bleu : cherche plateau apres le minimum : B-R maximal
    br=prof[:,2]-prof[:,0]; hi2=np.median(L[-8:]);
    kb=k0+np.argmax(br[k0:]);  blu=L[kb]
    s=np.interp((blu+hi2)/2,L[kb:],d[kb:]); g=np.interp((lo+blu)/2,L[k0:kb+1],d[k0:kb+1])
    print("x=%4d  E=%.2f  fin noir=%.2f  S=%.2f | E->S %.2f px, noir %.2f px | niveaux %.0f %.0f %.0f %.0f"%(x0,e,g,s,s-e,g-e,hi,lo,blu,hi2), " ".join("%3.0f"%v for v in L[8:44:2]))
