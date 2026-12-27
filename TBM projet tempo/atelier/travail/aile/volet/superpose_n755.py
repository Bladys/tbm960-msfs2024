# -*- coding: utf-8 -*-
"""photo N755JG | rendu cale | melange | contours. superpose_n755.py rendu.png x0 y0 x1 y1 sortie.jpg [hauteur]"""
import sys; sys.dont_write_bytecode=True
import numpy as np
from PIL import Image
from scipy.ndimage import sobel,gaussian_filter
SRC="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_photos/avions/N755JG_TBM900_volet_LDG.jpg"
x0,y0,x1,y1=(int(v) for v in sys.argv[2:6]); H=int(sys.argv[7]) if len(sys.argv)>7 else 700; W=int(H*(x1-x0)/(y1-y0))
a=np.asarray(Image.open(SRC).convert("RGB").crop((x0,y0,x1,y1)).resize((W,H),Image.LANCZOS),float); m=np.asarray(Image.open(sys.argv[1]).convert("RGB").resize((W,H),Image.LANCZOS),float); l=gaussian_filter(m.mean(2),1.0); e=np.hypot(sobel(l,0),sobel(l,1)); e=np.clip((e-22)/30,0,1)[...,None]; o=a*(1-e)+np.array([255,0,0])*e
F=np.full((H*2+10,W*2+10,3),255.0); F[:,:,1]=0; F[:H,:W]=a; F[:H,W+10:]=m; F[H+10:,:W]=.5*a+.5*m; F[H+10:,W+10:]=o; Image.fromarray(np.clip(F,0,255).astype(np.uint8)).save(sys.argv[6],quality=92); print(sys.argv[6],F.shape)
