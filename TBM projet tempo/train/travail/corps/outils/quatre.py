import sys
from PIL import Image
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; D=W+"/train/travail/corps"; w=int(sys.argv[2]) if len(sys.argv)>2 else 960; h=w*3//4
im=Image.new("RGB",(2*w+8,2*h+8))
for i,k in enumerate(sys.argv[1]):
    im.paste(Image.open(D+"/vues/tr_%s.png"%k).convert("RGB").resize((w,h),Image.LANCZOS),((i%2)*(w+8),(i//2)*(h+8)))
im.save(D+"/vues/pl_quatre.jpg",quality=90)
