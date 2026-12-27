# compare la boite d'encre de chaque texte entre la vraie capture et la notre (pixels 1920) ; n'affiche que les ecarts > 0,8 px
import json, sys, numpy as np
from PIL import Image
B='H:/TBM 980/TBM 960/TBM projet tempo/'
A=np.asarray(Image.open(B+'cockpit/recherche/photos/images/16c_mfd_capture_moteur_coupe.jpg').convert('RGB')).astype(float)
N=np.asarray(Image.open(B+'cockpit_d/g3000/essai/'+sys.argv[1]).convert('RGB')).astype(float)
def bord(p,s0):
    m=p.max(); s=m*0.5; i=np.where(p>=s)[0]; a,b=i[0],i[-1]
    x0=a-(p[a]-s)/max(p[a]-p[a-1],1e-6) if a else 0; x1=b+1+(p[b]-s)/max(p[b]-p[b+1],1e-6) if b<len(p)-1 else len(p)
    return x0,x1
def boite(im,z,mode):
    x0,y0,x1,y1=z; c=im[y0:y1,x0:x1]; v=c.max(axis=2) if mode!='n' else 255-c.max(axis=2)
    px=np.sort(v,axis=0)[-2:].mean(axis=0); py=np.sort(v,axis=1)[:,-3:].mean(axis=1); a=bord(px,0); b=bord(py,0); return np.array([x0+a[0],y0+b[0],x0+a[1],y0+b[1]])
n=0; T=[]
for t,z,m in json.load(open(B+'cockpit_d/g3000/outils/etiquettes_zones.json',encoding='utf-8')):
    a=boite(A,z,m); b=boite(N,z,m); d=b-a; T.append(np.abs(d))
    if np.abs(d).max()>0.8: print('%-18s gauche %+5.1f haut %+5.1f droite %+5.1f bas %+5.1f'%(t,*d)); n+=1
T=np.array(T); print(n,'textes sur',len(T),'au-dela de 0,8 px ; ecart moyen %.2f px'%T.mean())
D=np.abs(A[:1200,:419]-N[:1200,:419]).mean(axis=2); print('ecart moyen des couleurs %.1f / 255'%D.mean())
Image.fromarray(np.clip(D*2,0,255).astype('uint8')).save(B+'cockpit_d/g3000/essai/mesures/diff.png')
