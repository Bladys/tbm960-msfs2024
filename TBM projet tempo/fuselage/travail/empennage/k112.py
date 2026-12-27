# k112.py : loupes photo (en haut) | rendu (en bas) sur la vue de dessus redressee ; arguments : x0,y0,x1,y1 ... (px redresses), s=echelle
import sys
from k110 import *
A=[a for a in sys.argv[1:] if "=" not in a]; s=float(dict(a.split("=") for a in sys.argv[1:] if "=" in a).get("s",16)); T=[]
for a in A:
    x0,y0,x1,y1=(float(t) for t in a.split(",")); p,r=grille(P(x0,y0,x1,y1,s),x0,y0,s),grille(R(x0,y0,x1,y1,s),x0,y0,s); q=Image.new("RGB",(p.width,2*p.height+6)); q.paste(p,(0,0)); q.paste(r,(0,p.height+6)); T.append(q)
o=Image.new("RGB",(sum(t.width+8 for t in T)-8,max(t.height for t in T))); X=0
for t in T: o.paste(t,(X,0)); X+=t.width+8
o.save("ref/q5.jpg",quality=93); print(o.size)
