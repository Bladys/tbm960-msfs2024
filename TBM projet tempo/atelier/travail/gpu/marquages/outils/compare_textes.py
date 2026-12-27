import sys
sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W+"travail/gpu/marquages/outils",W+"gpu",W+"commun"]
import numpy as np
from PIL import Image, ImageDraw
import dessins_gpu_marquages as D
from contours import *
from chiffres import lit
T=W+"travail/gpu/marquages/"; BL=np.array([255,255,255],np.float32); SO=np.array([32,34,40],np.float32)
S="H:/TBM 980/TBM 960/TBM projet tempo/"
# 1. serie sur le flanc gauche de la planche B (vue 4K, 3840 px) : 98 px de capitale a l'agrandissement 2
im=Image.open(S+"gpu/archive/GPU-Raystudio/01_Vues_4K/02_Gauche.png").convert("RGB").crop((1330,880,2120,1010)); im=im.resize((1580,260),Image.LANCZOS)
t=D.Toile(1580,260,1,1,fond=BL); D.serie(t,103,186.5,97.5,D.NOIR); m=t.image(opaque=True); d=ImageDraw.Draw(im)
for c in contours(encre(m),128.): d.line([tuple(p) for p in c]+[tuple(c[0])],fill=(255,0,0),width=2)
h=Image.new("RGB",(1580,530),"white"); h.paste(im,(0,0)); h.paste(m,(0,270)); h.save(T+"ref/cmp_serie.png")
# 2. puissance sur la planche C
box=(556,232,634,284); Z=20; c=lit("planche_C_sombre_2050.png",box,Z); t=D.Toile(c.width,c.height,1,1,fond=SO); q=332/25*Z
D.puissance(t,(562+72/25-556)*Z,(238+425/25-232)*Z,(238+884/25-232)*Z,q,D.BLANC); m=t.image(opaque=True); d=ImageDraw.Draw(c)
for k in contours(255-encre(m),128.): d.line([tuple(p) for p in k]+[tuple(k[0])],fill=(255,0,0),width=3)
h=Image.new("RGB",(c.width,2*c.height+10),"white"); h.paste(c,(0,0)); h.paste(m,(0,c.height+10)); h=h.resize((h.width*2//3,h.height*2//3),Image.LANCZOS); h.save(T+"ref/cmp_puissance.png"); print(h.size)
