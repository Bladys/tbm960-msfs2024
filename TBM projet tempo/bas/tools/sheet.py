import sys,glob
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
d0=sys.argv[1]; W,H,N=480,320,4
o=Image.new('RGB',(W*N,H*3)); dr=ImageDraw.Draw(o)
for i in range(12):
    p='%s/sheet_%02d.jpg'%(d0,i+1); im=Image.open(p).convert('RGB'); x,y=(i%N)*W,(i//N)*H
    o.paste(im,(x,y)); dr.rectangle((x,y,x+34,y+18),fill=(255,255,0)); dr.text((x+8,y+4),str(i+1),fill=(200,0,0))
o.save(d0+'/sheet.jpg',quality=90)
