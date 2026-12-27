# usage: crop.py src out x0 y0 x1 y1 zoom
from PIL import Image
import sys, os
T=r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results"
o=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\portes"
s,out,x0,y0,x1,y1,z=sys.argv[1:8]
p=s if os.path.isabs(s) else os.path.join(T,s)
im=Image.open(p).convert('RGB').crop((int(x0),int(y0),int(x1),int(y1)))
z=float(z); im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS)
im.save(os.path.join(o,out),quality=92); print(out,im.size)
