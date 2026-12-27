# -*- coding: utf-8 -*-
"""met face à face une zone de la planche A et le même gros plan du rendu, calé sur la caméra de la planche A"""
import sys; D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/caisse/"
from PIL import Image
P="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/groupe_de_parc/planche_A_photo.png"
A=Image.open(P).convert("RGB"); L=[]
for a in sys.argv[2:]:
    n,x0,y0,x1,y1=a.split(","); b=tuple(map(int,(x0,y0,x1,y1))); r=A.crop(b); r=r.resize((900,round(900*r.height/r.width)),Image.LANCZOS); v=Image.open(D+"vues/"+n+".png").convert("RGB"); v=v.resize((900,round(900*v.height/v.width)),Image.LANCZOS); h=max(r.height,v.height); w=Image.new("RGB",(1808,h)); w.paste(r,(0,0)); w.paste(v,(908,0)); L.append(w)
W=Image.new("RGB",(1808,sum(x.height+8 for x in L))); y=0
for x in L: W.paste(x,(0,y)); y+=x.height+8
W.save(D+"vues/"+sys.argv[1]+".png"); print(W.size)
