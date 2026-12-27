import warnings; warnings.filterwarnings("ignore")
import pymupdf as fitz, os
pdf=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\refs\pim960\pim960.pdf"
out=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\portes"
d=fitz.open(pdf)
for pg,clip,z in ((90,None,3),(609,None,4),(610,None,4),(611,None,4)):
    p=d[pg-1]
    pix=p.get_pixmap(matrix=fitz.Matrix(z,z),clip=fitz.Rect(*clip) if clip else p.rect,alpha=False)
    pix.save(os.path.join(out,'pg_%03d.png'%pg)); print(pg,pix.width,pix.height)
