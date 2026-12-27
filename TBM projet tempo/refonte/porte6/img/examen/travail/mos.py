import sys
from PIL import Image,ImageDraw
out=sys.argv[1]; ns=sys.argv[2:]; W,H=800,453
M=Image.new("RGB",(W*2,H*((len(ns)+1)//2)),(255,255,255))
for i,n in enumerate(ns):
    im=Image.open(n).resize((W,H),Image.LANCZOS); d=ImageDraw.Draw(im); d.rectangle((0,0,110,18),fill=(0,0,0)); d.text((4,3),n.split("/")[-1],fill=(255,255,0)); M.paste(im,(W*(i%2),H*(i//2)))
M.save(out,quality=92)
