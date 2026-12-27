import sys,glob,os
from PIL import Image,ImageDraw
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
def planche(files,out,cols=6,w=330,h=250):
    n=len(files); rows=(n+cols-1)//cols
    P=Image.new("RGB",(cols*w,rows*h),(30,30,30)); d=ImageDraw.Draw(P)
    for i,f in enumerate(files):
        im=Image.open(f).convert("RGB"); s=im.size; im.thumbnail((w-6,h-22)); x,y=(i%cols)*w,(i//cols)*h; P.paste(im,(x+3,y+18)); d.text((x+4,y+3),os.path.basename(f)+" %dx%d"%s,fill=(255,255,0))
    P.save(out,quality=88)
if __name__=="__main__":
    planche(sorted(glob.glob(W+"train/photos/*.jpg")),sys.argv[1]+"/pl_photos.jpg",8,250,200)
    planche(sorted(glob.glob(W+"train/vues/*.jpg")),sys.argv[1]+"/pl_vues.jpg",5,400,300)
