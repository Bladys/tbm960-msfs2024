# z14.py x0,y0,x1,y1 [...] : zooms de N14NX avec regle en px d'origine -> ref/q4.jpg
import sys; from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None; FO=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",14); I=Image.open("../../recherche/empennage/photos/aero25_833_960.jpg").convert("RGB")
def z(b,w=940):
    h=int(w*(b[3]-b[1])/(b[2]-b[0])); im=I.transform((w,h),Image.EXTENT,tuple(b),Image.BICUBIC); d=ImageDraw.Draw(im); k=w/(b[2]-b[0]); p=next(q for q in (5,10,20,50,100,200) if q*k>60)
    for u in range(int(b[0]//p+1)*p,int(b[2]),p): d.line([((u-b[0])*k,0),((u-b[0])*k,8)],fill=(255,0,0)); d.text(((u-b[0])*k+2,0),str(u),fill=(255,40,40),font=FO)
    for u in range(int(b[1]//p+1)*p,int(b[3]),p): d.line([(0,(u-b[1])*k),(8,(u-b[1])*k)],fill=(255,0,0)); d.text((2,(u-b[1])*k),str(u),fill=(255,40,40),font=FO)
    return im
if __name__=="__main__":
    L=[z([float(q) for q in a.split(",")]) for a in sys.argv[1:]]; H=[max(i.height for i in L[r:r+2]) for r in range(0,len(L),2)]; o=Image.new("RGB",(1890,sum(H)+6*len(H))); y=0
    for r in range(0,len(L),2):
        for j,i in enumerate(L[r:r+2]): o.paste(i,(j*950,y))
        y+=H[r//2]+6
    o.save("ref/q4.jpg",quality=92); print(o.size)
