import fitz, sys, os
pdf=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\refs\pim960\pim960.pdf"
out=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\portes"
d=fitz.open(pdf)
print(len(d))
# (page 1-based, name, clip rect in points or None, zoom)
p=d[656]; print(p.rect)
jobs=[
 (657,'f7312_haut',(70,150,260,430),6),
 (657,'f7312_bas',(150,370,560,820),4),
 (660,'f7313_haut',(60,140,320,370),6),
 (660,'f7313_bas',(60,390,540,800),4),
]
for pg,name,clip,z in jobs:
    p=d[pg-1]
    r=fitz.Rect(*clip) if clip else p.rect
    pix=p.get_pixmap(matrix=fitz.Matrix(z,z),clip=r,alpha=False)
    f=os.path.join(out,name+'.png'); pix.save(f); print(name,pix.width,pix.height)
