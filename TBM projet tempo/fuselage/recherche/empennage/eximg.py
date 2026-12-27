import sys, warnings
warnings.filterwarnings("ignore")
import fitz
d=fitz.open(sys.argv[1]); pre=sys.argv[2]
for n in sys.argv[3:]:
    p=d[int(n)-1]
    for k,i in enumerate(p.get_images(full=True)):
        pm=fitz.Pixmap(d,i[0])
        if pm.colorspace and pm.colorspace.n>3: pm=fitz.Pixmap(fitz.csRGB,pm)
        f="%s%s_%d.png"%(pre,n,k); pm.save(f); print(f,pm.width,pm.height,p.get_image_rects(i[0]))
