import sys,glob,os
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
fs=sorted(glob.glob(sys.argv[1]+'/webfetch-*.jpg')+glob.glob(sys.argv[1]+'/webfetch-*.webp')+glob.glob(sys.argv[1]+'/webfetch-*.png'))
W,H,N=240,170,8; per=48; k=0
for s in range(0,len(fs),per):
    o=Image.new('RGB',(W*N,H*6),(40,40,40)); dr=ImageDraw.Draw(o)
    for i,p in enumerate(fs[s:s+per]):
        try:
            im=Image.open(p); im.draft('RGB',(W*2,H*2)); im=im.convert('RGB'); sz=Image.open(p).size; im.thumbnail((W,H-14))
        except Exception as e: continue
        x,y=(i%N)*W,(i//N)*H; o.paste(im,(x,y+14)); dr.text((x+2,y+1),os.path.basename(p)[-10:-4].strip('.')+' %dx%d'%sz,fill=(255,255,0))
    o.save(sys.argv[2]+'/all_%d.jpg'%k,quality=85); k+=1
print(len(fs),k)
