import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/helice")
from outils import *
from PIL import ImageOps, ImageDraw
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/vues/"
n=3000; C=cam("n330kt"); az,el,r,d=reglage(C["pos"],(0,0,0),n,n); V=vcam(az,el,r,(0,0,0),n,n); print("px/in",V["f"]/d)
def g(im,b,e,p=20):
    dr=ImageDraw.Draw(im)
    for x in range(b[0]//p*p+p,b[2],p): dr.line([((x-b[0])*e,0),((x-b[0])*e,8)],fill=(255,255,0)); dr.text(((x-b[0])*e+2,8),str(x),fill=(255,0,0))
    for y in range(b[1]//p*p+p,b[3],p): dr.line([(0,(y-b[1])*e),(8,(y-b[1])*e)],fill=(255,255,0)); dr.text((10,(y-b[1])*e-5),str(y),fill=(255,0,0))
    return im
A=[]
for b,e in (((1355,1870,1530,2240),4),((1375,780,1560,1150),4)):
    im=redresse("n330kt",V,b,e); L=ImageOps.autocontrast(im.convert("L"),cutoff=(1,12)); A+=[g(im,b,e),g(L.convert("RGB"),b,e)]
h=max(a.height for a in A); o=Image.new("RGB",(sum(a.width for a in A)+30,h),(255,0,255)); x=0
for a in A: o.paste(a,(x,0)); x+=a.width+10
o.save(S+"boot_kt_photo.png"); print(o.size)
