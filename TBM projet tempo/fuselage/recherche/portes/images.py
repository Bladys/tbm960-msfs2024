import warnings; warnings.filterwarnings("ignore")
import pymupdf as fitz, os
pdf=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\refs\pim960\pim960.pdf"
out=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\portes"
d=fitz.open(pdf)
for pg in (88,89,90):
    p=d[pg-1]
    for i in p.get_images(full=True):
        x=d.extract_image(i[0]); f=os.path.join(out,'img_%03d_%d.%s'%(pg,i[0],x['ext']))
        open(f,'wb').write(x['image']); print(f,x['width'],x['height'],p.get_image_rects(i[0]))
