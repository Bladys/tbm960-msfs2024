# zpg.py : zooms gradues de N961PG (cote droit) ; arguments x0,y0,x1,y1
import sys; import z14
from PIL import Image
z14.I=Image.open("../../recherche/empennage/photos/N961PG_960.jpg").convert("RGB")
L=[z14.z([float(q) for q in a.split(",")]) for a in sys.argv[1:]]; H=[max(i.height for i in L[r:r+2]) for r in range(0,len(L),2)]; o=Image.new("RGB",(1890,sum(H)+6*len(H))); y=0
for r in range(0,len(L),2):
    for j,i in enumerate(L[r:r+2]): o.paste(i,(j*950,y))
    y+=H[r//2]+6
o.save("ref/q4.jpg",quality=92); print(o.size)
