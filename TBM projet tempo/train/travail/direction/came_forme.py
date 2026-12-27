"""Mise au net du contour de la came et des poches, avant de l'ecrire dans le module : trace le contour recale sur K et le contour reel."""
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); sys.dont_write_bytecode=True
import numpy as np, math
import cotes_train as K
from PIL import Image, ImageDraw
D=K.DIR_CAME
AVG=[(4.931,-.071),(4.797,.06),(4.597,.214),(4.396,.362),(4.19,.487),(3.875,.653),(3.661,.744),(3.444,.817),(3.275,.842),(3.216,.833),(2.973,.769),(2.732,.71),(2.491,.647),(2.372,.618),(2.251,.583),(2.134,.56),(2.021,.565),(1.913,.599)]
AVD=[(-2.392,.62),(-2.532,.518),(-2.619,.503),(-2.726,.503),(-3.042,.551),(-3.253,.572),(-3.359,.577),(-3.575,.533),(-3.793,.455),(-4.012,.351),(-4.234,.199),(-4.455,.037),(-4.679,-.182),(-4.792,-.314)]
P=dict(bg=[(3.914,-.221),(3.842,-.275),(3.711,-.31),(3.203,-.329),(2.446,-.354),(2.322,-.351),(2.204,-.299),(2.142,-.202),(2.137,-.062),(2.175,.124),(2.222,.284),(2.357,.344),(2.551,.384),(2.944,.477),(3.337,.557),(3.588,.539),(3.77,.478),(3.875,.336),(3.911,.164),(3.932,-.031)],
 bd=[(-2.172,-.334),(-2.298,-.38),(-2.964,-.394),(-3.686,-.401),(-3.8,-.325),(-3.861,-.182),(-3.864,-.058),(-3.795,.069),(-3.668,.152),(-3.456,.237),(-3.305,.318),(-3.148,.304),(-2.789,.247),(-2.43,.176),(-2.252,.123),(-2.154,-.002),(-2.143,-.152)])
s=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); d=D["z_ar"]+.50
av=lambda p:(p[0],p[1]+d*float(s((abs(p[0])-2.4)/2.2)))
def poche(p):
    x,z=p; L=AVG if x>0 else AVD; q=sorted((abs(a),b) for a,b in L); zf=float(np.interp(abs(x),[a for a,_ in q],[b for _,b in q])); t=np.clip((z+.5)/(zf+.5),0,1); return (x,z+d*float((1-t)+t*s((abs(x)-2.4)/2.2)))
im=Image.new("RGB",(1500,620),"white"); g=ImageDraw.Draw(im); T=lambda p:(750+140*p[0],240-140*p[1])
for L,c in ((AVG,"red"),(AVD,"red")):
    g.line([T(p) for p in L],fill="grey"); g.line([T(av(p)) for p in L],fill=c,width=2)
for k,L in P.items():
    g.line([T(p) for p in L+L[:1]],fill="grey"); g.line([T(poche(p)) for p in L+L[:1]],fill="blue",width=2)
for z,c in ((-.5,"grey"),(D["z_ar"],"red")): g.line([T((-4.9,z)),T((-2.4,z))],fill=c); g.line([T((4.9,z)),T((2.4,z))],fill=c)
im.save(D and "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/photo/came_forme.png"); print(d,[tuple(np.round(poche(p),3)) for p in P["bg"]])
