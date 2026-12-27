import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from mes import *
from PIL import Image, ImageDraw
def loupe(vue,x0,y0,x1,y1,z,nom,pas=10):
    im=Image.open(W+"vues/%s.jpg"%vue).convert("RGB"); k=im.width/1172
    a=im.crop((int(x0*k),int(y0*k),int(x1*k),int(y1*k))).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS); d=ImageDraw.Draw(a)
    for x in range(int(x0)//pas*pas+pas,int(x1),pas): d.line([((x-x0)*z,0),((x-x0)*z,a.height)],fill=(0,255,255) if x%(5*pas)==0 else (0,110,110)); d.text(((x-x0)*z+2,2),str(x),fill=(255,0,0))
    for y in range(int(y0)//pas*pas+pas,int(y1),pas): d.line([(0,(y-y0)*z),(a.width,(y-y0)*z)],fill=(0,255,255) if y%(5*pas)==0 else (0,110,110)); d.text((2,(y-y0)*z+2),str(y),fill=(255,0,0))
    a.save(W+"travail/trappes/ref/"+nom); print(nom,a.size)
if __name__=="__main__":
    v=sys.argv[1]; b=[float(t) for t in sys.argv[2].split(",")]; loupe(v,*b,float(sys.argv[3]),sys.argv[4],int(sys.argv[5]) if len(sys.argv)>5 else 10)
