import sys
from PIL import Image, ImageDraw
O="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/antennes/img/"
def c(f,b,z,n,g=1.0,grid=0):
    im=Image.open(O+f).convert("RGB")
    b=tuple(int(v) for v in b)
    k=im.crop(b); k=k.resize((int(k.width*z),int(k.height*z)),Image.LANCZOS)
    if g!=1: k=k.point([int(255*((i/255)**(1/g))) for i in range(256)]*3)
    if grid:
        d=ImageDraw.Draw(k)
        x=(b[0]//grid+1)*grid
        while x<b[2]:
            X=(x-b[0])*z; d.line([(X,0),(X,14)],fill=(255,0,0)); d.text((X+2,2),str(x),fill=(255,0,0)); x+=grid
        y=(b[1]//grid+1)*grid
        while y<b[3]:
            Y=(y-b[1])*z; d.line([(0,Y),(14,Y)],fill=(255,0,0)); d.text((2,Y+2),str(y),fill=(255,0,0)); y+=grid
    k.save(O+n,quality=94); print(n,k.size,b)
if __name__=="__main__":
    a=sys.argv
    c(a[1],[float(v) for v in a[2].split(",")],float(a[3]),a[4],float(a[5]),int(a[6]))
