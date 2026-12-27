# -*- coding: utf-8 -*-
"""Trace en fil de fer les cotes prevues de la porte sur la photo 3l95vt et sur z1ljcq (camera du puits), pour verifier avant de modeliser."""
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from puits import *
from mes import proj, ouvre, ferme
from PIL import Image, ImageDraw
T=SP+"/train/"
q=Z["q"]; FR=list(Z["FR"]); k=FR.index(410.0); C=Cam(q[6*k:6*k+6],q[-3:])
def lignes(c):
    L=[]; A=np.linspace(-45.2,-87.2,60); uf=lambda a:K.x_charniere(a)-.03
    L.append(("cyan",[(0,0,a) for a in A])); L.append(("cyan",[(uf(a),0,a) for a in A if a>-80.7]))
    for u in (.22,.95): L.append(("red",[(u,.2,a) for a in np.linspace(-48.13,-62.65,20)])); L.append(("red",[(u,.2,a) for a in np.linspace(-66.7,-73.9,12)])); L.append(("red",[(u,.2,a) for a in np.linspace(-74.1,-81.25,12)]))
    for b in (3.53,4.94,6.36,7.80,9.30,10.82,12.35,14.01,15.46,16.9): L.append(("yellow",[(.48,.2,-45.05-b),(.68,.2,-45.05-b)]))
    for b in (.5,1.58,2.66): L.append(("yellow",[(.45,.2,-45.05-b),(.65,.2,-45.05-b)]))
    L.append(("lime",[(1.70,.60,a) for a in np.linspace(-47.15,-79,40)])); L.append(("lime",[(uf(a)-1.45,.60,a) for a in np.linspace(-47.15,-79,40)])); L.append(("lime",[(1.70,.6,-47.15),(4.4,.6,-47.15)]))
    return L
for nom,f,P,ech in (("3l95vt",T+"vues/3l95vt.jpg",lambda c,X:proj("3l95vt",X),2.0),("z1ljcq",T+"photos/z1ljcq.jpg",lambda c,X:C.px(X),1.5)):
    im=Image.open(f).convert("RGB"); s=ech if nom!="3l95vt" else ech*1172/im.width*im.width/1172; im=im.resize((int(im.width*ech),int(im.height*ech)),3); d=ImageDraw.Draw(im); r=(im.width/ech)/1172 if nom=="3l95vt" else 1.0
    for c in (1,-1):
        if nom=="z1ljcq" and c>0: continue
        for col,L in lignes(c):
            p=P(c,[ouvre(c,*x) for x in L])*ech*r; d.line([tuple(x) for x in p if np.isfinite(x).all()],fill=col,width=1)
    im.save(T+"travail/trappes/ref/fil_%s.jpg"%nom,quality=90); print(nom,im.size)
im=Image.open(T+"travail/trappes/ref/fil_3l95vt.jpg"); W_,H_=im.size
im.crop((int(W_*.77),int(H_*.22),int(W_*.86),int(H_*.70))).resize((int(W_*.09*4),int(H_*.48*4)),3).save(T+"travail/trappes/ref/fil_l95_g.jpg",quality=90)
im.crop((0,int(H_*.22),int(W_*.20),int(H_*.70))).resize((int(W_*.20*3),int(H_*.48*3)),3).save(T+"travail/trappes/ref/fil_l95_d.jpg",quality=90)
im=Image.open(T+"travail/trappes/ref/fil_z1ljcq.jpg"); print(im.size); im.crop((int(580*1.5),int(100*1.5),int(1280*1.5),int(600*1.5))).resize((1575,1125),3).save(T+"travail/trappes/ref/fil_z1.jpg",quality=90)
