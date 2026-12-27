# -*- coding: utf-8 -*-
"""position du trait sombre plaque / carenage sur N755JG par rapport a l'intrados du volet (bout E et bout I), en mm perpendiculaires a la corde"""
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/"
c=np.load(D+"cam_n755.npz")["c"]; b=np.load(D+"bords_34.npz")
def rot(v): t=np.linalg.norm(v); k=v/max(t,1e-12); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(X): R=rot(c[3:6]); q=(X-c[:3])@R.T; f=np.exp(c[6]); return np.stack([952+c[7]+f*q[:,0]/q[:,2],510+c[8]+f*q[:,1]/q[:,2]],1)
a=np.asarray(Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_photos/avions/N755JG_TBM900_volet_LDG.jpg").convert("L"),float); a=gaussian_filter(a,.6)
for k in "EI":
    s=b["s"+k]; B,Q,H=proj(b["bas"+k]),proj(b["bas20"+k]),proj(b["haut"+k]); u=(Q-B)/20.
    print("==",k,"px/mm perpendiculaire",np.linalg.norm(u,axis=1).mean().round(3))
    d=np.arange(-30,45,.5); P=[]
    for i in range(len(s)): P.append(map_coordinates(a,[B[i,1]+d*u[i,1],B[i,0]+d*u[i,0]],order=1))
    P=np.array(P)
    for i in range(0,len(s),4):
        i0,i1=max(0,i-2),min(len(s),i+3); m=P[i0:i1].mean(0); l=np.interp(d,[d[0],d[-1]],[m[:10].mean(),m[-10:].mean()]); z=(d>-12)&(d<32); j=np.nonzero(z)[0][np.argmin((m-gaussian_filter(m,14))[z])]; dem=m[j]+.5*(min(m[max(0,j-16):j].max(),m[j:j+16].max())-m[j]); g=j
        while g>0 and m[g]<dem: g-=1
        h=j
        while h<len(m)-1 and m[h]<dem: h+=1
        print("s %3d  trait a %+5.1f mm sous l'intrados  largeur mi-hauteur %.1f mm  niveau %3.0f contre %3.0f (plaque) %3.0f (carenage)  epaisseur du volet %.0f"%(s[i],d[j],d[h]-d[g],m[j],m[max(0,j-16):j].max(),m[j:j+16].max(),b["ep"+k][i]))
q=proj(b["visE"]); print("vis E calculees",q.round(1),"photo (1600,166) (1662.5,231.5)")
