# couper.py <src> x0,y0,x1,y1 zoom out [gamma] [grid]
import sys
from PIL import Image, ImageDraw
def cut(src,b,z,out,g=1.0,grid=50):
    im=Image.open('img/'+src).convert('RGB'); k=im.crop(b).resize((int((b[2]-b[0])*z),int((b[3]-b[1])*z)),Image.LANCZOS)
    if g!=1: k=k.point(lambda v:min(255,int(255*(v/255)**(1/g))))
    d=ImageDraw.Draw(k)
    for x in range((b[0]//grid+1)*grid,b[2],grid): d.line([((x-b[0])*z,0),((x-b[0])*z,10)],fill=(255,0,0)); d.text(((x-b[0])*z+2,1),str(x),fill=(255,0,0))
    for y in range((b[1]//grid+1)*grid,b[3],grid): d.line([(0,(y-b[1])*z),(10,(y-b[1])*z)],fill=(255,0,0)); d.text((2,(y-b[1])*z+1),str(y),fill=(255,0,0))
    k.save('img/'+out,quality=92); print(out,k.size)
if __name__=='__main__':
    a=sys.argv; cut(a[1],tuple(int(v) for v in a[2].split(',')),float(a[3]),a[4],float(a[5]) if len(a)>5 else 1.0,int(a[6]) if len(a)>6 else 50)
