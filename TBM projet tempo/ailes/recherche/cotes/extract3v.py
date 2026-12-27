import warnings; warnings.filterwarnings('ignore')
import fitz,sys,os
out=sys.argv[1]
jobs=[('empennage/pim700ab.pdf',[13,14,15,16],'700ab'),('empennage/pim850.pdf',[15,16],'850'),('empennage/pim900e1r5.pdf',[17,18],'900'),('antennes/pdf/pim930_1227.pdf',[29,30],'930'),('empennage/pim940.pdf',[33,34],'940'),('empennage/pim980.pdf',[12,13],'980'),('empennage/guide960.pdf',[18,31],'guide960'),(r'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf',[12,13],'960')]
for f,pp,tag in jobs:
    d=fitz.open(f)
    for p in pp:
        pg=d[p-1]
        for k,im in enumerate(pg.get_images(full=True)):
            if im[2]<300: continue
            pix=fitz.Pixmap(d,im[0])
            if pix.colorspace is None:
                import numpy as np
                from PIL import Image
                a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.stride)[:,:pix.width]
                fn=os.path.join(out,'src_%s_p%d_%d.png'%(tag,p,k)); Image.fromarray(a).save(fn); print(fn,pix.width,pix.height,'mask',pg.get_image_rects(im[0])); continue
            if pix.colorspace.n!=3 or pix.alpha: pix=fitz.Pixmap(fitz.csRGB,pix); pix=fitz.Pixmap(pix,0) if pix.alpha else pix
            r=pg.get_image_rects(im[0])
            fn=os.path.join(out,'src_%s_p%d_%d.png'%(tag,p,k))
            pix.save(fn)
            print(fn,pix.width,pix.height,pix.n,r,'smask',im[1])
