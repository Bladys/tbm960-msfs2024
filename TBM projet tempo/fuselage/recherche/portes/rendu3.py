import warnings; warnings.filterwarnings("ignore")
import pymupdf as fitz, os
pdf=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\refs\pim960\pim960.pdf"
out=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\portes"
d=fitz.open(pdf)
for pg in (12,84,86,87,88,89,608,609,610,611,612):
    p=d[pg-1]
    dr=p.get_drawings()
    im=p.get_images(full=True)
    print(pg,p.rect,'drawings',len(dr),'images',[(i[0],i[2],i[3]) for i in im])
for pg in (87,88,89):
    p=d[pg-1]
    pix=p.get_pixmap(matrix=fitz.Matrix(4,4),alpha=False)
    pix.save(os.path.join(out,'plac_%03d.png'%pg)); print(pix.width,pix.height)
