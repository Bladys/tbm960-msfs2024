# -*- coding: utf-8 -*-
"""zones de la planche A et du rendu camA3 (3x), même échelle : nom=x,y,l,h (planche) et décalage dx,dy du rendu"""
import sys; from PIL import Image
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/caisse/"
A=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/groupe_de_parc/planche_A_photo.png").convert("RGB"); B=Image.open(D+"vues/"+sys.argv[2]+".png").convert("RGB"); L=[]
for a in sys.argv[3:]:
    x,y,l,h,dx,dy=map(float,a.split(",")); r=A.crop((int(x),int(y),int(x+l),int(y+h))); f=950/l; r=r.resize((950,round(h*f)),Image.LANCZOS); v=B.crop((int(3*(x+dx)),int(3*(y+dy)),int(3*(x+dx+l)),int(3*(y+dy+h)))).resize(r.size,Image.LANCZOS)
    w=Image.new("RGB",(1908,r.height)); w.paste(r,(0,0)); w.paste(v,(958,0)); L.append(w)
W=Image.new("RGB",(1908,sum(x.height+8 for x in L))); y=0
for x in L: W.paste(x,(0,y)); y+=x.height+8
W.save(D+"vues/"+sys.argv[1]+".png"); print(W.size)
