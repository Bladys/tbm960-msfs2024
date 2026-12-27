# redresse un plan x = cste (abscisse a, ordonnee y) a partir d'une photo dont la camera est connue ; graduations en pouces
import sys, numpy as np; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/soute/outils")
from pnp import *; from PIL import Image, ImageDraw, ImageFont; from scipy.ndimage import map_coordinates
VUES={"1872":("photos/puits_ar_1872_grand.jpg",lambda u,v:(47+1.13*(u-300),80+1.604*(v-200)),"cam1872.npy"),"1899":("photos/puits_ar_1899_grand.jpg",lambda u,v:(13+1.305*(u-950),93+1.851*(v-250)),"cam1899.npy")}
def redresse(vue,x,a0,a1,y0,y1,E,sortie,gam=.8,axe=0):
    f,conv,cam=VUES[vue]; k=Cam(np.load(SP+"/train/travail/soute/outils/"+cam)); im=np.asarray(Image.open(SP+"/train/"+f).convert("RGB")).astype(float); W,H=int((a1-a0)*E),int((y1-y0)*E); s,t=np.meshgrid(np.arange(W),np.arange(H))
    A=a1-(s+.5)/E if axe==0 else None; Y=y1-(t+.5)/E
    P=np.stack([np.full_like(A,x),Y,A],-1).reshape(-1,3); q=k.px(P); u,v=conv(q[:,0],q[:,1]); z=(P-k.c)@k.R.T; ok=(z[:,2]>.1)&(u>=0)&(u<im.shape[1]-1)&(v>=0)&(v<im.shape[0]-1)
    O=np.zeros((H*W,3)); 
    for c in range(3): O[:,c]=map_coordinates(im[...,c],[v,u],order=1,mode="constant")
    O[~ok]=0; O=(255*(O/255)**gam).reshape(H,W,3).astype(np.uint8); J=Image.fromarray(O); d=ImageDraw.Draw(J); ft=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15)
    for a in np.arange(np.ceil(a0),a1): X=(a1-a)*E; d.line((X,0,X,H),fill=(0,200,200)); d.text((X+2,2),"%g"%a,fill=(255,0,255),font=ft)
    for y in np.arange(np.ceil(y0),y1): Yp=(y1-y)*E; d.line((0,Yp,W,Yp),fill=(0,200,200)); d.text((2,Yp+1),"%g"%y,fill=(255,0,255),font=ft)
    J.save(sortie,quality=92); print(sortie,J.size)
if __name__=="__main__":
    c=SP+"/train/travail/soute/cmp/"
    redresse("1872",-7.4,-93,-76,-26,-17,90,c+"r_1872_x74.jpg"); redresse("1899",-7.4,-93,-82,-26,-17,130,c+"r_1899_x74.jpg"); redresse("1899",-6.3,-93,-86,-26,-17,150,c+"r_1899_x63.jpg")
