import sys, os, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
os.chdir(W+"fuselage/pointage"); sys.path[:0]=[W+"fuselage/pointage"]
from calque import calque, proj
from PIL import Image
N=np.load(W+"fus3/lignes_neuf.npz"); V=np.load(W+"fus3/lignes_vieux.npz"); L=[]
for ph,cote in (("fhahf554","g"),("n330kt","g"),("n961pg","d"),("oeemh","g")):
    P=proj(ph,np.r_[N["seam"][60:181],N[cote]]); lo,hi=P.min(0)-60,P.max(0)+60
    if cote=="g": Q=proj(ph,N["seam"][118:241]); lo=np.minimum(lo,Q.min(0)-40); hi=np.maximum(hi,Q.max(0)+40)
    im=Image.open("photos/%s.jpg"%ph); lo=np.maximum(lo,0); hi=np.minimum(hi,im.size); cadre=(int(lo[0]),int(lo[1]),int(hi[0]-lo[0]),int(hi[1]-lo[1]))
    f=W+"fus3/pb_%s.jpg"%ph; calque(ph,[(V["seam"],(255,0,255)),(V[cote],(255,60,60)),(N["seam"],(0,255,255)),(N[cote],(255,255,0))],cadre,f,taille=1500,gamma=1.3); L.append(f)
