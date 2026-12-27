import sys,glob,os
from PIL import Image,ImageDraw,ImageSequence
d=sys.argv[1]
fs=sorted(glob.glob(os.path.join(d,'asobo_*.webp')))
W=560
sheet=Image.new('RGB',(W*4,(W+30)*2),(200,205,215))
dr=ImageDraw.Draw(sheet)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGBA').resize((W,W),Image.LANCZOS)
    bg=Image.new('RGBA',(W,W),(200,205,215,255)); bg.alpha_composite(im)
    x=(i%4)*W; y=(i//4)*(W+30)
    sheet.paste(bg.convert('RGB'),(x,y+30)); dr.text((x+8,y+8),os.path.basename(f),fill=(0,0,0))
sheet.save(os.path.join(d,'planche_asobo_chocks.png'))
im=Image.open(os.path.join(d,'doc_covers_6_chocks.webp')).convert('RGBA'); bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im); bg.convert('RGB').resize((im.width*2,im.height*2),Image.LANCZOS).save(os.path.join(d,'doc_covers_6_chocks_x2.png'))
im=Image.open(os.path.join(d,'doc_covers_10_collisions.webp')).convert('RGBA'); bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im); bg.convert('RGB').resize((im.width*2,im.height*2),Image.LANCZOS).save(os.path.join(d,'doc_covers_10_collisions_x2.png'))
g=Image.open(os.path.join(d,'doc_covers_7_chocks_helper.gif'))
fr=[]
for k,f in enumerate(ImageSequence.Iterator(g)):
    fr.append(f.convert('RGB').copy())
print(len(fr), [f.size for f in fr[:2]])
n=len(fr); c=7; r=(n+c-1)//c
sh=Image.new('RGB',(550*c//2,484*r//2))
for k,f in enumerate(fr): sh.paste(f.resize((275,242),Image.LANCZOS),((k%c)*275,(k//c)*242))
sh.save(os.path.join(d,'doc_covers_7_frames.png'))
for k in (0,n//4,n//2,3*n//4,n-1): fr[k].resize((1100,968),Image.LANCZOS).save(os.path.join(d,'doc_covers_7_frame_%02d.png'%k))
