from PIL import Image
import sys
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
L=[W+"fus3/porte_pilote/ref/icelight_900.jpg",W+"avion/revue/travail_gauche/y23_platine.png",W+"avion/revue/travail_gauche/y27_vis_platine.png",W+"fuselage/recherche/portes/cab960_porte.jpg",W+"fuselage/recherche/portes/hahf_pilote.jpg",W+"fuselage/recherche/portes/n330kt_XF.jpg"]
B=[None,None,None,(150,470,700,800),None,None]
im=[]
for f,b in zip(L,B):
    i=Image.open(f).convert("RGB")
    print(f,i.size)
    if b: i=i.crop(b)
    i.thumbnail((640,640)); 
    if max(i.size)<640: k=640/max(i.size); i=i.resize((int(i.width*k),int(i.height*k)),3)
    im.append(i)
s=Image.new("RGB",(1940,1300),(40,40,40))
for k,i in enumerate(im): s.paste(i,(650*(k%3),650*(k//3)))
s.save(W+"avion/corr/portes/img/ref1.jpg",quality=90)
