import sys
from PIL import Image, ImageDraw
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_portes/"
out, cols, l = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L=sys.argv[4:]
ims=[Image.open(T+"seq/"+f+".png").convert("RGB") for f in L]; w,h=ims[0].size; hh=int(l*h/w); r=(len(L)+cols-1)//cols
P=Image.new("RGB",(l*cols,hh*r))
for i,(f,im) in enumerate(zip(L,ims)):
    P.paste(im.resize((l,hh),Image.LANCZOS),((i%cols)*l,(i//cols)*hh)); d=ImageDraw.Draw(P); d.rectangle(((i%cols)*l+4,(i//cols)*hh+4,(i%cols)*l+120,(i//cols)*hh+22),fill=(0,0,0)); d.text(((i%cols)*l+8,(i//cols)*hh+8),f,fill=(255,255,0))
P.save(T+out,quality=90)
