# planche.py sortie colonnes largeur fichiers...  : planche de vignettes numerotees (fichiers de tool-results copies dans img/flickr)
import sys, os, shutil
from PIL import Image, ImageDraw
T="C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/"
O="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/antennes/img/"
out,n,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]
os.makedirs(O+"flickr",exist_ok=True)
ims=[]
for f in fs:
    a,b=f.split("=") if "=" in f else (f,f)
    src=T+a
    ext=os.path.splitext(a)[1]
    dst=O+"flickr/"+b+(ext if "." not in b else "")
    if os.path.exists(src): shutil.copy(src,dst)
    im=Image.open(dst).convert("RGB"); ims.append((b,im)); print(b,im.size)
h=int(w*0.7); r=(len(ims)+n-1)//n
S=Image.new("RGB",(n*w,r*h),(40,40,40)); d=ImageDraw.Draw(S)
for i,(b,im) in enumerate(ims):
    t=im.copy(); t.thumbnail((w-6,h-22)); x,y=(i%n)*w+3,(i//n)*h+18
    S.paste(t,(x,y)); d.text((x,y-15),b,fill=(255,255,0))
S.save(O+out,quality=90); print(S.size)
