import sys, os, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
os.chdir(W+"fuselage/pointage"); sys.path[:0]=[W+"fuselage/pointage"]
from calque import calque, proj, CAM
from PIL import Image
print(list(CAM))
N=np.load(W+"fus3/lignes_neuf.npz"); V=np.load(W+"fus3/lignes_vieux.npz")
for ph,k,m in (("n961pg","vd",90),("fhahf554","pi",60)):
    P=proj(ph,N[k]); lo,hi=P.min(0)-m,P.max(0)+m; cadre=(int(lo[0]),int(lo[1]),int(hi[0]-lo[0]),int(hi[1]-lo[1]))
    calque(ph,[(V[k],(255,0,255)),(N[k],(0,255,255))],cadre,W+"fus3/dr_%s.jpg"%ph,taille=1000,gamma=1.6)
