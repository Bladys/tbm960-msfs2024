import sys
sys.path.append(r"C:\Users\Rays\AppData\Roaming\Python\Python315\site-packages")
from PIL import Image
a=sys.argv
im=Image.open(a[1]).convert("RGB").crop(tuple(int(v) for v in a[3:7]))
s=float(a[7]); g=float(a[8])
im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
im=im.point(lambda v:int(255*((v/255.0)**g)))
im.save(a[2]); print(im.size)
