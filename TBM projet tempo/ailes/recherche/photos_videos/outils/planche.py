# usage: planche.py dst cols cellw cellh file...
import sys,os
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
dst=sys.argv[1]; cols=int(sys.argv[2]); cw=int(sys.argv[3]); ch=int(sys.argv[4]); fs=sys.argv[5:]
rows=(len(fs)+cols-1)//cols
S=Image.new('RGB',(cols*cw,rows*(ch+18)),(30,30,30)); d=ImageDraw.Draw(S)
try: ft=ImageFont.truetype('arial.ttf',13)
except Exception: ft=None
for i,f in enumerate(fs):
    x=(i%cols)*cw; y=(i//cols)*(ch+18)
    try:
        im=Image.open(f); W,H=im.size; im=im.convert('RGB'); im.thumbnail((cw-4,ch-4))
        S.paste(im,(x+2,y+18)); d.text((x+3,y+2),f'{os.path.basename(f)[:46]} {W}x{H}',fill=(255,255,0),font=ft)
    except Exception as e: d.text((x+3,y+2),os.path.basename(f)+' '+str(e)[:30],fill=(255,0,0),font=ft)
S.save(dst,quality=88); print(S.size)
