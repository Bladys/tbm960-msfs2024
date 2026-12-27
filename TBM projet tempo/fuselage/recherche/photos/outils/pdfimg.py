# usage: pdfimg.py prefix outdir file.pdf [minpx]
import sys, fitz, io
from PIL import Image
pre,out,f=sys.argv[1:4]; mn=int(sys.argv[4]) if len(sys.argv)>4 else 500
d=fitz.open(f); print(f.split("/")[-1], "pages", len(d))
seen=set()
for i,p in enumerate(d):
    for im in p.get_images(full=True):
        x=im[0]
        if x in seen: continue
        seen.add(x); w,h=im[2],im[3]
        if max(w,h)<mn: continue
        try:
            pm=fitz.Pixmap(d,x)
            if pm.colorspace and pm.colorspace.n!=3: pm=fitz.Pixmap(fitz.csRGB,pm)
            if pm.alpha: pm=fitz.Pixmap(pm,0)
            n=f"{out}/{pre}_p{i+1}_x{x}_{w}x{h}.jpg"; Image.open(io.BytesIO(pm.tobytes("png"))).convert("RGB").save(n,quality=92); print("  p",i+1,x,w,h)
        except Exception as e: print("  ERR",i+1,x,w,h,e)
