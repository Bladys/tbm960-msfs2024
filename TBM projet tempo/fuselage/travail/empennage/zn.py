# zn.py [larg=1500] x0,y0,x1,y1 ... : zooms gradues de n2pd_4210_3840 -> ref/q4.jpg
import sys; from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None; I=Image.open("../../recherche/empennage/photos/n2pd_4210_3840.jpg").convert("RGB"); FO=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15); LG=int(next((a[5:] for a in sys.argv[1:] if a.startswith("larg=")),940))
def z(b,w=LG):
    h=int(w*(b[3]-b[1])/(b[2]-b[0])); im=I.transform((w,h),Image.EXTENT,tuple(b),Image.BICUBIC); d=ImageDraw.Draw(im); k=w/(b[2]-b[0]); p=max(1,[q for q in (1,2,5,10,20,50,100,200) if q>=(b[2]-b[0])/14][0])
    x=(int(b[0])//p+1)*p
    while x<b[2]: u=(x-b[0])*k; d.line([(u,0),(u,10)],fill=(255,40,40)); d.text((u+2,0),str(x),fill=(255,40,40),font=FO); x+=p
    y=(int(b[1])//p+1)*p
    while y<b[3]: u=(y-b[1])*k; d.line([(0,u),(10,u)],fill=(255,40,40)); d.text((2,u+1),str(y),fill=(255,40,40),font=FO); y+=p
    return im
if __name__=="__main__":
    L=[z([float(q) for q in a.split(",")]) for a in sys.argv[1:] if "=" not in a]; c=1 if LG>1000 else 2; H=[max(i.height for i in L[r:r+c]) for r in range(0,len(L),c)]; o=Image.new("RGB",(c*(LG+10),sum(H)+6*len(H))); y=0
    for r in range(0,len(L),c):
        for j,i in enumerate(L[r:r+c]): o.paste(i,(j*(LG+10),y))
        y+=H[r//c]+6
    o.save("ref/q4.jpg",quality=90); print(o.size)
