import warnings; warnings.filterwarnings("ignore")
import pymupdf, sys, os
from PIL import Image
T=r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results"
o=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\portes"
f,out=sys.argv[1:3]
d=pymupdf.open(os.path.join(T,f)); print(len(d))
for i,p in enumerate(d):
    print(i+1,p.rect,len(p.get_text()),[(x[2],x[3]) for x in p.get_images(full=True)][:6])
    if i<20: p.get_pixmap(matrix=pymupdf.Matrix(1.6,1.6),alpha=False).save(os.path.join(o,"%s_%02d.png"%(out,i+1)))
