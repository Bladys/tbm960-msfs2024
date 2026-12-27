# -*- coding: utf-8 -*-
"""photo recadree | rendu | melange. usage : cote_a_cote.py <photo> <rendu.png> <sortie.jpg> x0 y0 x1 y1 [hauteur]"""
import sys
from PIL import Image
p,r,o=sys.argv[1:4]; b=tuple(float(v) for v in sys.argv[4:8]); a=Image.open(p).convert("RGB").crop(tuple(int(round(v)) for v in b)); m=Image.open(r).convert("RGB"); H=int(sys.argv[8]) if len(sys.argv)>8 else 900; k=lambda i:i.resize((int(i.width*H/i.height),H),Image.LANCZOS); a,m=k(a),k(m); m=m.resize(a.size); c=Image.blend(a,m,.5); F=Image.new("RGB",(a.width*3+20,H),(255,0,255)); F.paste(a,(0,0)); F.paste(m,(a.width+10,0)); F.paste(c,(2*a.width+20,0)); F.save(o,quality=92); print(o,F.size)
