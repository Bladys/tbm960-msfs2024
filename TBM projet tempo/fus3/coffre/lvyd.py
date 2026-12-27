# projection sur la video LVYd ou LVY1 (cameras calees par l'auteur du coffre) des aretes du modele, et retour photo -> ventre
import sys, json, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
sys.path[:0]=[W+"fus3/coffre", W+"fus3/coffre/src"]
from scipy.spatial.transform import Rotation as Ro
class Cam:
    def __init__(s, nom):
        z=json.load(open(W+"fuselage/travail/coffre/cal/"+nom+".json")); s.p=np.array(z["p"],float); s.w,s.h=z["w"],z["h"]; s.f=s.p[0]; s.R=Ro.from_rotvec(s.p[2:5]).as_matrix(); s.pos=s.p[5:8]
    def proj(s,P):
        q=(np.asarray(P,float).reshape(-1,3)-s.pos)@s.R.T; x,y=q[:,0]/q[:,2],q[:,1]/q[:,2]; k=1+s.p[1]*(x*x+y*y); return np.stack([s.w/2+s.f*k*x,s.h/2+s.f*k*y],1)
def planche(cam, photo, npz, noms, cadre, sortie, taille=1500, gamma=1.8, extra=(), pts=()):
    from coupe import charge
    from sur_photo import aretes, COUL
    from PIL import Image, ImageDraw
    D=charge(*npz.split(",")); im=Image.open(W+"fuselage/recherche/videos/stills/"+photo).convert("RGB"); x0,y0,x1,y1=cadre; k=taille/(x1-x0); im=im.crop(cadre).resize((taille,int((y1-y0)*k)),Image.LANCZOS); im=im.point([int(255*(i/255)**(1/gamma)) for i in range(256)]*3); j=im.copy(); d=ImageDraw.Draw(j); i=0
    for n in noms:
        for o in [q for q in D if q.startswith(n)]:
            q,E=aretes(*D[o],cam.pos); p=(cam.proj(q)-[x0,y0])*k
            for a,b in E: d.line([tuple(p[a]),tuple(p[b])],fill=COUL[i%8],width=1)
            d.text((6,6+14*i),o,fill=COUL[i%8]); i+=1
    for X,c in extra: d.line([tuple(q) for q in (cam.proj(X)-[x0,y0])*k],fill=c,width=2)
    for X,c in pts:
        for q in (cam.proj(X)-[x0,y0])*k: d.ellipse([q[0]-5,q[1]-5,q[0]+5,q[1]+5],outline=c,width=2)
    cote=im.size[0]>=im.size[1]*1.6; r=Image.new("RGB",(im.size[0],2*im.size[1]+6) if cote else (2*im.size[0]+6,im.size[1])); r.paste(im,(0,0)); r.paste(j,(0,im.size[1]+6) if cote else (im.size[0]+6,0)); r.save(sortie,quality=90); print(sortie,r.size)
if __name__=="__main__":
    import trous_fus_coffre as TC, pieces_fus_peau_purge as PP
