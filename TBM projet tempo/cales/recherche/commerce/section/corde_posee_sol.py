# Rope of a pair of chocks lying on the ground : free length LG between the two outer end faces, rope dia 16, holes 61.3 mm above ground, centre lines of the blocks at x = +-D.
# x along the aircraft, y outboard from the end faces, z up (mm). Relaxation of a chain of 10 mm links : gravity, ground, bending. Estimate, not a measured rope.
import numpy as np, json, os
H=os.path.dirname(os.path.abspath(__file__)); LG,dia,zh=700.,16.,61.3; n=71; l=LG/(n-1); out={}
for nm,D in (('main_18x5.5',252.0),('nose_5.00-5',217.7)):
    t=np.linspace(0,np.pi,n); P=np.c_[D*np.cos(t),170*np.sin(t),np.full(n,zh)]; Q=P.copy()
    fix=lambda A:(A.__setitem__(0,(D,0,zh)),A.__setitem__(1,(D,l,zh)),A.__setitem__(-1,(-D,0,zh)),A.__setitem__(-2,(-D,l,zh)))
    for it in range(6000):
        V=(P-Q)*.96; Q=P.copy(); P=P+V; P[:,2]-=.03
        for _ in range(12):
            for k in (0,1):
                a,b=P[k:-1:2],P[k+1::2]; d=b-a; L=np.linalg.norm(d,axis=1,keepdims=True); c=d*(1-l/L)/2; P[k:-1:2]+=c; P[k+1::2]-=c
            m=(P[:-2]+P[2:])/2; e=(m-P[1:-1])*.10; P[1:-1]+=e; P[:-2]-=e/2; P[2:]-=e/2
            P[:,2]=np.maximum(P[:,2],dia/2); fix(P)
    s=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); a=P[1:-1]-P[:-2]; b=P[2:]-P[1:-1]; w=np.arccos(np.clip((a*b).sum(1)/np.linalg.norm(a,axis=1)/np.linalg.norm(b,axis=1),-1,1)); R=l/np.maximum(w,1e-6)
    print(nm,'length',s.round(1),'reach outboard',P[:,1].max().round(0),'smallest bend radius',R.min().round(0),'touches the ground at y =',P[np.argmax(P[:,2]<dia/2+.3),1].round(0),'widest x',P[:,0].max().round(0))
    out[nm]=dict(block_centre_x_mm=D,free_length_mm=LG,rope_dia_mm=dia,points_mm=P[::2].round(1).tolist())
json.dump(out,open(H+'/corde_posee_sol.json','w'),indent=1)
from PIL import Image,ImageDraw
I=Image.new('RGB',(1500,700),'white'); d=ImageDraw.Draw(I)
for j,(nm,o) in enumerate(out.items()):
    cx=375+j*750; T=lambda p:(cx+p[0]*1.2,360+p[1]*1.2); X=o['block_centre_x_mm']
    for s in (1,-1): d.rectangle([cx+(s*X-83.5)*1.2,360-300*1.2+0,cx+(s*X+83.5)*1.2,360],fill=(50,50,50))
    r=223.5 if j==0 else 177.8; w=71 if j==0 else 63; d.rectangle([cx-r*1.2,360-(150+w)*1.2,cx+r*1.2,360-(150-w)*1.2],outline=(150,150,150),width=3)
    d.line([T(p) for p in o['points_mm']],fill=(225,165,10),width=19,joint='curve'); d.text((cx-60,20),nm+' (seen from above)',fill='red')
I.save(H+'/corde_posee_sol.png')
