# -*- coding: utf-8 -*-
"""photo DGA | rendu (distorsion de l'objectif appliquee) | melange | contours du rendu sur la photo.
usage : superpose_dga.py <rendu.png> <boite du rendu x0 y0 x1 y1> <boite de la photo x0 y0 x1 y1> <sortie.jpg> [hauteur]"""
import sys; sys.dont_write_bytecode=True
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import map_coordinates, sobel, gaussian_filter
SRC="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM940_DGA1372_2021_sol_dessus_gauche_volets34_3488.jpg"
c=np.load("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/cam_dga.npz")["c"]; f=np.exp(c[6]); cx,cy=1744+c[7],1064+c[8]; k1=c[9]
r=np.asarray(Image.open(sys.argv[1]).convert("RGB"),float); R=[float(v) for v in sys.argv[2:6]]; B=[float(v) for v in sys.argv[6:10]]; H=int(sys.argv[11]) if len(sys.argv)>11 else 900
k=H/(B[3]-B[1]); W=int(round((B[2]-B[0])*k)); Y,X=np.mgrid[0:H,0:W]; px,py=B[0]+(X+.5)/k,B[1]+(Y+.5)/k; ud,vd=(px-cx)/f,(py-cy)/f; u,v=ud.copy(),vd.copy()
for _ in range(12): g=1+k1*(u*u+v*v); u,v=ud/g,vd/g
qx,qy=cx+f*u,cy+f*v; q=[(qy-R[1])/(R[3]-R[1])*r.shape[0]-.5,(qx-R[0])/(R[2]-R[0])*r.shape[1]-.5]; m=np.stack([map_coordinates(r[:,:,i],q,order=1,mode="nearest") for i in range(3)],2)
a=np.asarray(Image.open(SRC).convert("RGB").crop(tuple(int(v) for v in B)).resize((W,H),Image.LANCZOS),float); l=gaussian_filter(m.mean(2),1.0); e=np.hypot(sobel(l,0),sobel(l,1)); e=np.clip((e-22)/30,0,1)[...,None]; o=a*(1-e)+np.array([255,0,0])*e
F=np.full((H,W*4+30,3),255.0); F[:,:,1]=0
for i,z in enumerate((a,m,.5*a+.5*m,o)): F[:,i*(W+10):i*(W+10)+W]=z
Image.fromarray(np.clip(F,0,255).astype(np.uint8)).save(sys.argv[10],quality=92); print(sys.argv[10],F.shape)
