# les 5 zones les plus differentes entre le niveau 0 et le niveau 1 du fuselage, a la distance de passage (7,2 m), a l'echelle 1
import sys
from faces import *
from PIL import Image
IN=.0254;H=1440;FOV=50;ou=[]
for ouv,vs in ((0,('avg','d','ar','bas')),(1,('g','avg'))):
    pose=dict(O1) if ouv else dict(F0)
    A=scene(pose,0,bool(ouv));B=[]
    for nom in('FUSELAGE','CAPOT','MOTEUR','TRAIN','HELICE'):
        B+=[p for p in (scene(pose,1,bool(ouv)) if nom=='FUSELAGE' else A) if p['modele']==nom]
    P0=np.concatenate([p['P'] for p in A if p['modele']=='FUSELAGE']);c0=(P0.min(0)+P0.max(0))/2;foc=H/2/np.tan(np.radians(FOV/2));V=dict(avg=(55,10),g=(90,12),avd=(-55,10),d=(-90,12),ar=(150,12),bas=(60,-28))
    for v in vs:
        az,el=V[v];a,e=np.radians(az),np.radians(el);d=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]);C=cam(c0+d*7.2,c0,2*np.degrees(np.arctan(1100/2/foc)),1700,1100)
        ia=rendre(A,C,tt=1024,near=.05,amb=.6);ib=rendre(B,C,tt=1024,near=.05,amb=.6);dif=nd.uniform_filter(np.abs(ia[0]-ib[0]).max(2),7)
        for k in range(3):
            y,x=np.unravel_index(np.argmax(dif),dif.shape);y0=int(np.clip(y-60,0,1100-120));x0=int(np.clip(x-60,0,1700-120));z=ia[2][y,x];w=C['o']+(z if np.isfinite(z) else 7)*(C['f']+C['r']*(x-850)/C['foc']-C['u']*(y-550)/C['foc'])
            print(ouv,v,'px',x,y,'vers',np.round(w/IN,1),'ecart %.2f'%dif[y,x],flush=True)
            ou.append(np.concatenate([ia[0][y0:y0+120,x0:x0+120],ib[0][y0:y0+120,x0:x0+120]],1));dif[max(0,y-60):y+60,max(0,x-60):x+60]=0
while len(ou)%6: ou.append(np.zeros_like(ou[0]))
im=np.concatenate([np.concatenate(ou[i:i+6],1) for i in range(0,len(ou),6)],0);sauver(im,'lod1_detail.png',1.4)
