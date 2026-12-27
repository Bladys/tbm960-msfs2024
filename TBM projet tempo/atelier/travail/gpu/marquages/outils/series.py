# -*- coding: utf-8 -*-
"""Agrandit l'en-tete de la planche B (« GPU TBM SERIES ») avec une grille de reperage ; contours a mi-encre."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ajuste import *
from PIL import Image, ImageDraw, ImageFont
B="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/groupe_de_parc/planche_B_blanche_2060.png"; Z=20; X0,Y0,X1,Y1=496,20,836,54
def source(): q=Image.open(B).convert("RGB").crop((X0,Y0,X1,Y1)); return q.resize((q.width*Z,q.height*Z),Image.LANCZOS)
if __name__=="__main__":
    im=source(); V=encre(im); C=[c for c in contours(V,140.0) if abs(aire(c))>400]; C=sorted(C,key=lambda c:c[:,0].min())
    for n,c in enumerate(C): print(n,len(c),"aire %.0f"%aire(c),"x %.0f a %.0f"%(c[:,0].min(),c[:,0].max()),"y %.0f a %.0f"%(c[:,1].min(),c[:,1].max()))
    d=ImageDraw.Draw(im); f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15)
    for x in range(0,im.width,100): d.line([(x,0),(x,im.height)],fill=(255,0,0) if x%500==0 else (255,190,190)); d.text((x+2,2),str(x),font=f,fill=(255,0,0))
    for y in range(0,im.height,50): d.line([(0,y),(im.width,y)],fill=(0,0,255) if y%100==0 else (190,190,255)); 
    for x in range(0,im.width,1400):
        for y in range(0,im.height,100): d.text((x+2,y+2),str(y),font=f,fill=(0,0,255))
    for c in C: d.line([tuple(p) for p in c]+[tuple(c[0])],fill=(0,170,0),width=2)
    T=os.path.join(ICI,"..","ref"); k=1700
    for i in range(4): im.crop((i*k,0,min(im.width,(i+1)*k),im.height)).save(os.path.join(T,"serie_%d.png"%i))
