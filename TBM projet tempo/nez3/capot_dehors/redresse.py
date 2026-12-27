# remet la distorsion de la photo sur un rendu sous camera calee (rendu2.py ecrit nom.json) : redresse.py nom [nom...]
import sys, json, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates as mc
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/capot_dehors/vues/"
for n in sys.argv[1:]:
    j=json.load(open(D+n+".json")); im=np.asarray(Image.open(D+n+".png").convert("RGB"),float); x,y,w,h=j["box"]; L=j["larg"]; H=int(round(h*L/w)); WW,HH=j["taille"]; f,k=j["f"],j["k"]
    X,Y=np.meshgrid((np.arange(L)+.5)*w/L+x,(np.arange(H)+.5)*w/L+y); a,b=(X-WW/2)/f,(Y-HH/2)/f; u,v=a.copy(),b.copy()
    for _ in range(12): q=1+k*(u*u+v*v); u,v=a/q,b/q
    ux,uy,uw,uh=j["und"]; px=(WW/2+f*u-ux)/uw*im.shape[1]-.5; py=(HH/2+f*v-uy)/uh*im.shape[0]-.5
    o=np.stack([mc(im[...,c],[py,px],order=1,mode="nearest") for c in range(3)],-1); Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save(D+n+".png"); print(n,o.shape)
