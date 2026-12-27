import sys,os
from PIL import Image, ImageDraw
# usage: planche.py out cols cellw cellh files...
out=sys.argv[1]; cols=int(sys.argv[2]); cw=int(sys.argv[3]); ch=int(sys.argv[4]); fs=[]
import glob
for p in sys.argv[5:]: fs+=sorted(glob.glob(p)) if any(c in p for c in '*?') else [p]
rows=(len(fs)+cols-1)//cols
S=Image.new('RGB',(cols*cw,rows*ch),(30,30,30)); d=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    try:
        im=Image.open(f); im.draft('RGB',(cw*2,ch*2)); im=im.convert('RGB'); s=im.size; im.thumbnail((cw-4,ch-16))
    except Exception as e: s='ERR'; im=Image.new('RGB',(10,10))
    x,y=(i%cols)*cw,(i//cols)*ch; S.paste(im,(x+2,y+14)); d.text((x+3,y+1),"%d %s %s"%(i,os.path.basename(f)[:34],s if s=='ERR' else '%dx%d'%s),fill=(255,255,0))
S.save(out,quality=88); print(S.size,len(fs))
