"""apparent shift of the flap trailing edge on the RIAT photo for several flap angles (rigid rotation about the axis of the 'cotes' topic), against the measured residuals"""
import sys; sys.dont_write_bytecode=True
C="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"; sys.path.insert(0,C)
import numpy as np, riat as R, aile_off as A
x=np.load(C+'riat_cam2.npy'); cam=x[:7]; z0,fg,fd=x[7:10]; print('camera arm %.1f Y %.1f z %.1f'%tuple(cam[:3]))
def zte(y,fl): return R.zq(y,z0,fl)-np.sin(np.radians(2))*.75*A.c(y)
def rot(ar,z,y,fl,d):
    ax=5.7339-.0630*y; zz=zte(y,fl)-.217*A.c(y)+(.78-1)*0; d=np.radians(d); dx,dz=ar-ax,z-zz; return ax+dx*np.cos(d)+dz*np.sin(d),zz-dx*np.sin(d)+dz*np.cos(d)
for sg,fl,nom in ((-1,fg,'LEFT'),(1,fd,'RIGHT')):
    for y in (1.2,2.4,3.6,4.8):
        P0=np.array([A.TE(y),sg*y,zte(y,fl)]); v=P0-cam[:3]; v/=np.linalg.norm(v)
        t=R.proj(cam,[P0,[A.TE(y+.05),sg*(y+.05),zte(y+.05,fl)]]); u=(t[1]-t[0])/np.linalg.norm(t[1]-t[0]); n=np.array([-u[1],u[0]]); h=[]
        for d in (0,2,4,10,34):
            ar,z=rot(P0[0],P0[2],y,fl,d); h.append(round(float((R.proj(cam,[[ar,sg*y,z]])[0]-t[0])@n),1))
        print(nom,'|Y| %.1f'%y,'ray dir (arm,Y,z)',np.round(v,2),'apparent normal shift px for 0 2 4 10 34 deg',h,' px per m aft %.0f'%abs((R.proj(cam,[[P0[0]+.1,P0[1],P0[2]]])[0]-t[0])@n*10))
