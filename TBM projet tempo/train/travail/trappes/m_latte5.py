# -*- coding: utf-8 -*-
"""Ou finit la latte avant gauche sur la photo 3l95vt ?"""
from m_cam2 import *
c=1; d=DEG[c]; q=lambda u,v,b: pjc(pt3(c,u,v,b,d),x)[0]
print("deg",DEG)
for nom,u,v in (("levre latte",.25,.49),("joint dessus",.115,.54),("joint dedans",.27,.385),("axe charniere",0,0),("plateau 1.56",1.56,.62)):
    print(nom)
    for a in (-47.5,-50,-52,-54,-56,-58,-60,-62.65,-64,-66.7,-70,-74,-78,-81.3,-87.3):
        p=q(u,v,-45.05-a); print("   a %.2f  (%.1f ; %.1f)"%(a,p[0],p[1]))
