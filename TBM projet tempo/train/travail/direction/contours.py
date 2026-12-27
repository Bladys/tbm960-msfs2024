"""Contours du levier en V et du relais, ramenes en pouces, traces a l'echelle pour verification."""
import numpy as np, math
from PIL import Image, ImageDraw
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/photo/"
C=np.array([475,356.]); A=np.array([433,231.2]); VA=np.array([408,178.]); VB=np.array([-319.8,234.7]); I=np.linalg.inv(np.stack([VA,VB],1))
def loc(p,k=1.0):
    p=C+(np.asarray(p,float)-C)/k; a,b=I@(p-A); return np.array([b*4.35*-.8660254, a*4.5-b*4.35*.5])      # (X, Z) relatif a l'arbre droit
raw=[(443,127.5),(468,140),(480.7,159.6),(503,184.6),(489.6,184.6),(507.5,202.5),(514.6,211.4),(525,213),(534,209.6),(545,215),(650,305),(698.6,336),(741,373),(758,376),(781,366.7),(808,350),(838,345),(868,350),(888,363),(901,386.7),(906.8,412.6),(900,437.9),(888.3,454.7),(831,495.2),(699.5,503.6),(689.4,498.5),(676,486.7),(640.6,456.4),(560,395.7),(479,340),(452,320),(439.6,315.7),(420,320),(395,338),(320,397),(198.6,478),(154.8,508.3),(124.5,530),(106,538.6),(87.4,537),(60.4,525),(42,501.6),(35.2,467.9),(42,434),(53.7,420.7),(80.7,397),(121,365),(330,215),(416,151)]
im=Image.new("RGB",(1500,1000),"white"); g=ImageDraw.Draw(im); T=lambda q:(900+120*q[0]*-1*-1, 420-120*q[1])
def trace(k,col):
    L=[loc(p,k(p) if callable(k) else k) for p in raw]; g.line([T(q) for q in L+L[:1]],fill=col,width=2); return L
a=trace(1.0,(200,200,200))
def k(p):
    x,y=p
    d=np.hypot(*(np.array(p)-[431,224]))
    return 1.055 if d<115 else (1.048 if x<431 else 1.0)
b=trace(k,(220,30,30))
for c,r,q in (((0,0),.75,"k"),((0,4.5),.71,"b"),((-.866*4.35,-.5*4.35),.58,"b"),((0,0),.317,"k")):
    x,y=T(c); g.ellipse([x-120*r,y-120*r,x+120*r,y+120*r],outline="blue")
im.save(D+"contour_v.png")
for p,q in zip(raw,b): print(p,np.round(q,3).tolist(),end="; ")
