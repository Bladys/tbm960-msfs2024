import sys,os,math
from PIL import Image, ImageDraw
# usage: planche.py out cols cellw cellh files...
out=sys.argv[1]; cols=int(sys.argv[2]); cw=int(sys.argv[3]); ch=int(sys.argv[4]); files=sys.argv[5:]
rows=math.ceil(len(files)/cols)
W=Image.new('RGB',(cols*cw,rows*(ch+14)),(30,30,30)); d=ImageDraw.Draw(W)
for i,f in enumerate(files):
    try:
        im=Image.open(f).convert('RGB')
    except Exception as e:
        print('bad',f,e); continue
    s0=im.size
    im.thumbnail((cw,ch),Image.LANCZOS)
    x=(i%cols)*cw; y=(i//cols)*(ch+14)
    W.paste(im,(x+(cw-im.width)//2,y+14+(ch-im.height)//2))
    d.text((x+3,y+1),'%d %s %dx%d'%(i,os.path.basename(f)[:46],s0[0],s0[1]),fill=(255,255,0))
W.save(out,quality=90); print(out,W.size,len(files))
