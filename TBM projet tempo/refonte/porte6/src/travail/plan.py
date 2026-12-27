"""dessine les courbes communes dans la carte (s, a)"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import numpy as np, peau as K
from PIL import Image, ImageDraw
Z=9; W,H=int((284-88)*Z),int(150*Z); im=Image.new("RGB",(W,H),(255,255,255)); d=ImageDraw.Draw(im); f=lambda q:[((-90-a)*Z,(75-s)*Z) for s,a in q]      # nez a gauche, gauche de l'avion en bas ? s>0 en bas
f=lambda q:[((-88-a)*Z,(75+s)*Z) for s,a in q]
col={"p":(200,0,0),"v":(0,120,200),"F":(0,120,200),"R":(0,120,200),"m":(0,140,60),"b":(150,90,0),"c":(200,0,200),"a":(90,90,90),"i":(200,0,0)}
for n in K.NOMS:
    c=K.C(n); q=np.r_[c.q,c.q[:1]] if c.ferme else c.q; d.line(f(q),fill=col[n[0]],width=2); d.text(f(c.q[len(c.q)//3:len(c.q)//3+1])[0],n,fill=(0,0,0))
    sg=np.linalg.norm(np.diff(q,axis=0),axis=1); print("%-18s L %6.0f mm  s %6.1f %6.1f  a %7.1f %7.1f  pas %.4f..%.4f"%(n,c.longueur_mm,c.q[:,0].min(),c.q[:,0].max(),c.q[:,1].min(),c.q[:,1].max(),sg.min(),sg.max()))
for n in list(K.EXT)+["F1","F2","F3","R1","R2","R3","R4","pare_brise_g","pare_brise_d"]: q=K.verre(n).q; d.line(f(np.r_[q,q[:1]]),fill=(190,190,190))
for n in ("SUP_030_G","SUP_030_D","SUP_028","SUP_029","SUP_035","SUP_033","NOIR_1","NOIR_2","SUP_027","SUP_026","SUP_024","SUP_025"): q=K.trou_plafond(n).q; d.line(f(np.r_[q,q[:1]]),fill=(120,120,120))
im.save("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/peau_plan.png")
