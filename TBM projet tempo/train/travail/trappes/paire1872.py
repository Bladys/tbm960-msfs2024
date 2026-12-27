from PIL import Image, ImageOps
P="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"
a=Image.open(P+"photos/puits_ar_1872_grand.jpg").convert("RGB").resize((1640,922),Image.LANCZOS); b=Image.open(P+"travail/trappes/vues/v1872.png").convert("RGB")
z=(0,560,1160,922); a=a.crop(z); b=b.crop(z); o=Image.new("RGB",(a.width,a.height*2+8),(255,0,255)); o.paste(ImageOps.autocontrast(a,cutoff=1),(0,0)); o.paste(b,(0,a.height+8)); o.save(P+"travail/trappes/vues/v1872_paire.jpg",quality=92); print(o.size)
