# cote.py nom : photo a gauche, rendu a droite, meme cadrage
import sys
from PIL import Image
n=sys.argv[1]; b=[int(v) for v in sys.argv[2:6]] if len(sys.argv)>5 else None; k=float(sys.argv[6]) if len(sys.argv)>6 else 1
a=Image.open(f'../../vues_fus/{n}.jpg').convert('RGB'); r=Image.open(f'vues/r_{n}.png').convert('RGB').resize(a.size)
if b: a=a.crop(b); r=r.crop(b)
if k!=1: a=a.resize((int(a.width*k),int(a.height*k)),Image.LANCZOS); r=r.resize(a.size,Image.LANCZOS)
im=Image.new('RGB',(a.width*2+8,a.height),(255,0,0)); im.paste(a,(0,0)); im.paste(r,(a.width+8,0)); im.save(f'vu/cote_{n}.jpg',quality=88); print(im.size)
