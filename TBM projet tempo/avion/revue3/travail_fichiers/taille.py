# l'avion a la taille ou chaque niveau s'affiche vraiment (ecran de 1440 lignes), rendu 4 fois plus fin puis reduit, agrandi ensuite 3 fois pour lecture
import sys
from faces import *
from PIL import Image
IN=.0254
g0=np.concatenate([p['P'] for p in G('FUSELAGE',0).prims(F0)]);c0=(g0.min(0)+g0.max(0))/2;R=np.linalg.norm(g0-c0,axis=1).max();print('sphere englobante du fuselage : centre',np.round(c0/IN),'rayon %.2f m'%R)
H=1440;L=[]
for pct,duo in ((16,(2,3)),(5,(3,4))):
    for az,el in ((55,8),(-60,10)):
        li=[]
        for l in (0,)+duo:
            pr=scene(dict(F0),l,False,sans=('GPU_CABLE',));a,e=np.radians(az),np.radians(el);d=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)])
            fov=50;D=R/np.sin(np.radians(fov/2)*1) if 0 else (2*R)/(pct/100*2*np.tan(np.radians(fov/2)))
            s=pct/100*H*1.15;w=int(s*4);foc=H/2/np.tan(np.radians(fov/2))*4
            C=cam(c0+d*D,c0,2*np.degrees(np.arctan(w*.55/2/foc)),w,int(w*.55));im=rendre(pr,C,tt=512,near=.5,amb=.6)[0]
            im=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((w//4,int(w*.55)//4),Image.BOX)
            k=3 if pct==16 else 9;im=im.resize((im.width*k,im.height*k),Image.NEAREST);li.append(np.asarray(im))
        L.append(np.concatenate(li,1))
w=max(x.shape[1] for x in L);L=[np.pad(x,((0,8),(0,w-x.shape[1]),(0,0))) for x in L];Image.fromarray(np.concatenate(L,0)).save('taille_reelle.png')
