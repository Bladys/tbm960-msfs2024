# photo | rendu | melange, meme cadrage
import sys
from PIL import Image, ImageOps, ImageEnhance
S='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/'
for k in sys.argv[1:]:
    a=Image.open(S+'ref/photo_%s.png'%k).convert('RGB'); b=Image.open(S+'vues/r_%s.png'%k).convert('RGB').resize(a.size)
    a=ImageOps.autocontrast(a,cutoff=.5); a=ImageEnhance.Brightness(a).enhance(1.25)
    h=900; w=round(a.width*h/a.height); a,b=a.resize((w,h)),b.resize((w,h)); o=Image.new('RGB',(3*w+20,h),'white'); o.paste(a,(0,0)); o.paste(b,(w+10,0)); o.paste(Image.blend(a,b,.5),(2*w+20,0)); o.save(S+'vues/duo_%s.png'%k); print(o.size)
