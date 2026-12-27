import sys,os
from PIL import Image,ImageDraw,ImageEnhance
d=sys.argv[1]
names=['asobo_02_L250_W270_H85','asobo_02_L300_W570_H120','asobo_02_L440_W400_H120','asobo_02_L520_W370_H120']
S=20
out=Image.new('RGB',(2*48*S+20,2*46*S+20),(0,0,0))
for i,n in enumerate(names):
    im=Image.open(os.path.join(d,n+'.webp')).convert('RGBA'); bg=Image.new('RGBA',im.size,(90,90,90,255)); bg.alpha_composite(im); im=bg.convert('RGB')
    x0,y0,x1,y1=[(48,84,96,130),(56,84,104,130),(44,84,92,130),(40,84,88,130)][i]
    c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*S,(y1-y0)*S),Image.BICUBIC)
    c=ImageEnhance.Brightness(c).enhance(1.6)
    dr=ImageDraw.Draw(c)
    for x in range(x0,x1):
        if x%5==0:
            dr.line([((x-x0)*S,0),((x-x0)*S,c.height)],fill=(0,200,255) if x%10==0 else (0,110,140),width=1); dr.text(((x-x0)*S+2,2),str(x),fill=(255,255,255))
    for y in range(y0,y1):
        if y%5==0:
            dr.line([(0,(y-y0)*S),(c.width,(y-y0)*S)],fill=(0,200,255) if y%10==0 else (0,110,140),width=1); dr.text((2,(y-y0)*S+2),str(y),fill=(255,255,255))
    dr.text((300,20),n,fill=(255,255,0))
    out.paste(c,((i%2)*(48*S+20),(i//2)*(46*S+20)))
out.save(os.path.join(d,'grille_bloc_avant_bas.png')); print(out.size)
