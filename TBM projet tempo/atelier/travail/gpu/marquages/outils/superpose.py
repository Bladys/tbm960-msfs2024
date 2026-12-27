# -*- coding: utf-8 -*-
"""Superpose mon logo a la source : contours a mi-encre des deux images, apres la meme chaine de reduction et d'agrandissement que la source."""
import sys, os
sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W+"travail/gpu/marquages/outils",W+"gpu",W+"commun"]
import numpy as np
from PIL import Image, ImageDraw
import dessins_gpu_marquages as D
from contours import *
from ajuste import ecarts, espace
T=W+"travail/gpu/marquages/"
src=Image.open(SRC).convert("RGB"); X0,Y0=100,551; k=9.529; LW,LH=382,111                     # emprise de la source dans la vue 4K
t=D.Toile(3640,1058,1.0,1.0,(X0,Y0),fond=np.array([255,255,255],np.float32)); D.logo(t); fin=t.image(opaque=True)
moi=fin.resize((LW,LH),Image.BOX).resize((3640,1058),Image.LANCZOS)
s=src.crop((X0,Y0,X0+3640,Y0+1058)); a,b=np.asarray(s).astype(float),np.asarray(moi).astype(float); print("ecart moyen des couleurs (0 a 255) : %.2f ; pixels a plus de 60 : %.2f %%"%(np.abs(a-b).mean(),100*(np.abs(a-b).max(2)>60).mean()))
N="arc_gris R R_trou a a_trou avion y s t u d d_trou i i_point o o_trou".split()
CS=sorted([c for c in contours(encre(s),128.0) if abs(aire(c))>300],key=lambda c:c[:,0].min()); CM=sorted([c for c in contours(encre(moi),128.0) if abs(aire(c))>300],key=lambda c:c[:,0].min()); CF=sorted([c for c in contours(encre(fin),128.0) if abs(aire(c))>300],key=lambda c:c[:,0].min()); print(len(CS),len(CM),len(CF),"contours")
pire=0; tous=[]
for n,c,m in zip(N,CS,CM):
    e=np.abs(ecarts(m,espace(c))); tous.append(e); print("%-8s ecart moyen %.2f  95 %% %.2f  max %.2f px"%(n,e.mean(),np.percentile(e,95),e.max()))
e=np.concatenate(tous); print("ENSEMBLE : moyen %.2f px, 95 %% %.2f px, max %.2f px, soit %.3f %%, %.3f %% et %.3f %% de la largeur du mot (3043 px)"%(e.mean(),np.percentile(e,95),e.max(),*(100*q/3043.1 for q in (e.mean(),np.percentile(e,95),e.max()))))
im=s.copy().convert("L").convert("RGB"); im=Image.blend(im,Image.new("RGB",im.size,"white"),.45); d=ImageDraw.Draw(im)
for c in CF: d.line([tuple(p) for p in c]+[tuple(c[0])],fill=(0,150,0),width=3)
im.save(T+"ref/logo_superpose.png")
h=Image.new("RGB",(1820,1070),"white"); h.paste(s.resize((1820,529),Image.LANCZOS),(0,0)); h.paste(fin.resize((1820,529),Image.LANCZOS),(0,541)); h.save(T+"ref/logo_source_et_dessin.png")
im.crop((0,0,1900,1058)).save(T+"ref/logo_superpose_g.png"); im.crop((1740,0,3640,1058)).save(T+"ref/logo_superpose_d.png")
