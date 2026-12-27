import sys, os
from PIL import Image, ImageDraw, ImageOps, ImageEnhance
B = r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\train_puits"
TR = r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results"
def imp(p):
    if os.path.isabs(p): return p
    for d in (B+r"\images", B+r"\vues", TR, B):
        q = os.path.join(d, p)
        if os.path.exists(q): return q
    raise SystemExit("introuvable "+p)
def copie(src, nom):
    im = Image.open(imp(src)); im = ImageOps.exif_transpose(im)
    print(src, im.size, im.mode)
    if im.mode not in ("RGB","L"): im = im.convert("RGB")
    im.save(B+"\\images\\"+nom, quality=95)
def crop(src, x0,y0,x1,y1, ech, out, grid=0, lum=1.0, contr=1.0):
    im = Image.open(imp(src)).convert("RGB")
    c = im.crop((int(x0),int(y0),int(x1),int(y1)))
    ech=float(ech)
    c = c.resize((max(1,int(c.width*ech)), max(1,int(c.height*ech))), Image.LANCZOS)
    if float(lum)!=1: c = ImageEnhance.Brightness(c).enhance(float(lum))
    if float(contr)!=1: c = ImageEnhance.Contrast(c).enhance(float(contr))
    g=int(grid)
    if g:
        d=ImageDraw.Draw(c)
        X=(int(x0)//g+1)*g
        while X<int(x1):
            u=(X-int(x0))*ech; d.line((u,0,u,c.height),fill=(255,0,0),width=1); d.text((u+2,2),str(X),fill=(255,255,0)); X+=g
        Y=(int(y0)//g+1)*g
        while Y<int(y1):
            v=(Y-int(y0))*ech; d.line((0,v,c.width,v),fill=(255,0,0),width=1); d.text((2,v+1),str(Y),fill=(255,255,0)); Y+=g
    c.save(B+"\\vues\\"+out, quality=92); print(out, c.size)
def taille(*ps):
    for p in ps:
        im=Image.open(imp(p)); print(p, im.size, im.mode, im.format)
if __name__=="__main__":
    f=sys.argv[1]; globals()[f](*sys.argv[2:])
