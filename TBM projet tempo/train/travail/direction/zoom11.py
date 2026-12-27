"""zoom11.py : pied des deux oreilles sur steer1_11 (vue de face), avec grille en pixels d'origine."""
import sys; from PIL import Image, ImageDraw
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/photo/"
T=[]
for ph,cad in (("steer1_11",(30,330,130,410)),("steer1_11",(820,330,920,410))):
    k=9.4; a=Image.open(D+ph+".png").convert("RGB").crop(cad).resize((int(100*k),int(80*k)),Image.LANCZOS); g=ImageDraw.Draw(a)
    for x in range(cad[0],cad[2],10): g.line([((x-cad[0])*k,0),((x-cad[0])*k,a.height)],fill=(0,170,170)); g.text(((x-cad[0])*k+2,2),str(x),fill=(255,0,0))
    for y in range(cad[1],cad[3],10): g.line([(0,(y-cad[1])*k),(a.width,(y-cad[1])*k)],fill=(0,170,170)); g.text((2,(y-cad[1])*k+2),str(y),fill=(255,0,0))
    T.append(a)
W=Image.new("RGB",(T[0].width*2+10,T[0].height),"white"); W.paste(T[0],(0,0)); W.paste(T[1],(T[0].width+10,0)); W.save(D+"z11.jpg",quality=92); print(W.size)
