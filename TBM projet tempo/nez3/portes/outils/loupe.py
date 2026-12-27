"""agrandit une zone : loupe.py <image> x,y,w,h <sortie> [largeur] [gamma] ; ou deux images cote a cote avec la meme zone en fractions"""
import sys
from PIL import Image
f,b,o=sys.argv[1:4]; L=int(sys.argv[4]) if len(sys.argv)>4 else 1500; g=float(sys.argv[5]) if len(sys.argv)>5 else 1.0
im=Image.open(f).convert("RGB"); x,y,w,h=[float(t) for t in b.split(",")]; im=im.crop((int(x),int(y),int(x+w),int(y+h))); k=L/w; im=im.resize((int(w*k),int(h*k)),Image.LANCZOS)
if g!=1: im=im.point([int(255*(i/255)**(1/g)) for i in range(256)]*3)
im.save(o,quality=93); print(im.size)
