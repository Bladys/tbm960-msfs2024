from PIL import Image, ImageDraw
import glob, os, sys
def planche(files,out,w=480,cols=4):
    ims=[]
    for f in files:
        im=Image.open(f).convert('RGB'); r=w/im.width; im=im.resize((w,int(im.height*r)))
        ImageDraw.Draw(im).text((4,4),os.path.basename(f),fill=(255,0,0)); ims.append(im)
    rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]
    H=sum(max(i.height for i in r) for r in rows)
    S=Image.new('RGB',(w*cols,H),(255,255,255)); y=0
    for r in rows:
        x=0
        for i in r: S.paste(i,(x,y)); x+=w
        y+=max(i.height for i in r)
    S.save(out,quality=88); print(out,S.size)
b=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad"
o=b+r"\fuselage\recherche\portes"
planche(sorted(glob.glob(b+r"\refs\user\*_v.jpg")+glob.glob(b+r"\refs\user\*.png")),o+r"\pl_user.jpg")
planche(sorted(glob.glob(b+r"\refs\video\*.jpg")),o+r"\pl_video.jpg")
