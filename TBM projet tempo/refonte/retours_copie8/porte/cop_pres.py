# haut et bas de la poche du copilote, de tres pres, sous trois angles ; SRC, NOM
import os, sys; N_=os.environ.get("NOM","copp"); sys.argv=["x","coind"]; src=open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf8").read().split('if v=="photo"')[0].replace('v not in ("dr","coind","prises")','False'); exec(src)
from PIL import Image as I_; S_=(.15,.35,-.9); L=[]
import numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]; import pieces6_prise as PR; C=PR.Creux(-1)
def h3(t,d,h): X,m,_,_=C.nu(np.array([float(t)]),np.array([d*C.k])); return tuple(X[0]+m[0]*h*C.k/25.4)
for o,(t,d),f in (((-12.6,22.3,-142.5),(2,58),14),((-12.6,22.3,-142.5),(98,58),14),((-17,21,-131),(50,58),3.4)): L.append(libre(o,h3(t,d,5),f,900,900,S_))
R=I_.new("RGB",(2712,900)); [R.paste(i,(k*906,0)) for k,i in enumerate(L)]; R.save("refonte/retours_copie8/porte/%s.jpg"%N_,quality=92)
