"""camera de la photo RIAT 2019 (TBM 700A no 125, vue de dessous) recalee sur le fuselage ET sur l'aile officielle (intrados NACA 430xx)
repere : bras (m), Y droite +, Z au-dessus du sol du plan"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, json, importlib.util, io, contextlib, os
from scipy.optimize import least_squares
from PIL import Image
from scipy.ndimage import gaussian_filter
import bords, aile_off as A
E="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/empennage/"
OUT="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
W,H=6720,4480
a=np.asarray(Image.open(E+'photos/riat19_orig.jpg').convert('RGB'),float)[1300:3750,1700:3900]
bords._M['ri']=np.stack([gaussian_filter(a[...,i],.8) for i in range(3)],-1); OFF=np.array([1700,1300.])
def bord(poly,pas=6,h=6,cote=0): 
    p=bords.affine('ri',np.asarray(poly,float)-OFF,pas=pas,h=h,cote=cote); return p[:,:2]+OFF
src=open(E+'ba_ri.py').read().split('best = None')[0]; exec(src)
cam0=np.load(E+'v/cam_ri.npy')
def zinf(arm,y,z0,fl):
    _,(al,zl)=A.section(min(max(y,.3),6.08),6.5,2.0,z0); o=np.argsort(al); return np.interp(arm,al[o],zl[o])+fl*(y/6.0805)**2
def zq(y,z0,fl): return z0+y*np.tan(np.radians(6.5))+fl*(y/6.0805)**2
L=dict(
 G_BA1=('LE',-1,bord([(1884,1600),(1948,1740),(1990,1828)],h=9,cote=-1)),
 G_BA2=('LE',-1,bord([(2056,1956),(2102,2050),(2150,2150),(2198,2250),(2246,2350),(2294,2448),(2342,2548),(2390,2648),(2418,2706)],h=9,cote=-1)),
 G_BF1=('TE',-1,bord([(2318,1520),(2380,1610),(2440,1696)])),
 G_BF2=('TE',-1,bord([(2508,1786),(2550,1849),(2621,1952),(2688,2051),(2751,2150),(2795,2214)])),
 G_BF3=('TE',-1,bord([(2846,2286),(2900,2370),(3000,2516),(3100,2664)])),
 D_BF=('TE',1,bord([(3322,3030),(3400,3148),(3440,3208)])),
 D_BF2=('TE',1,bord([(3480,3268),(3540,3362),(3610,3480)])),
 D_BA=('LE',1,bord([(2660,3040),(2718,3100),(2828,3203),(2934,3302),(3040,3402),(3142,3500),(3225,3580)],h=10,cote=-1)))
def filtre(P):
    P=np.asarray(P); m=np.ones(len(P),bool)
    for _ in range(8):
        c=P[m].mean(0); u,s,v=np.linalg.svd(P[m]-c); r=(P-c)@v[1]; e=max(r[m].std(),.2); m=abs(r)<2.5*e
    return P[m],r[m].std()
for k in L:
    q,s=filtre(L[k][2]); L[k]=(L[k][0],L[k][1],q); 
    if __name__=='__main__': print('%-6s %d pts sd %.2f px'%(k,len(q),s))
# stations connues : (bras approx, |y|, cote, surface) ; axe des carenages de volet (photo 960 : .82 2.84 5.05), joint d'emplanture .757, bout 6.340
ST=[(-1,.757,(2437,2740),'LE',5),(-1,6.340,(2290,1412),'BOUT',5)]
def res(x,tout=False):
    cam=x[:7]; z0,fg,fd=x[7:10]; X=x[10:].reshape(-1,3); r=[((X-PR)/SG).ravel(),((proj(cam,X)-UV)/PS[:,None]).ravel(),[(x[6]-np.log(58240.))/.03]]; e={}
    for k,(n,sg,P) in L.items():
        Y=np.linspace(.9,6.0,2); ar=A.LE(Y) if n=='LE' else A.TE(Y); fl=fg if sg<0 else fd
        z=[ (zq(y,z0,fl)+np.sin(np.radians(2))*.25*A.c(y) if n=='LE' else zq(y,z0,fl)-np.sin(np.radians(2))*.75*A.c(y)) for y in Y]
        q=proj(cam,np.c_[ar,sg*Y,z]); t=q[1]-q[0]; t/=np.linalg.norm(t); nn=np.array([-t[1],t[0]]); m=(P-q[0])@nn; e[k]=m; r.append(m/1.5/np.sqrt(len(m)/8))
    y=.757; z=zq(y,z0,fg)+.0349*.25*A.c(y); q=proj(cam,[[A.LE(y),-y,z]])[0]; e['racine BA']=q-np.array([2437,2741]); r.append(e['racine BA']/5)
    r.append([(z0-1.0)/.08,(fg-.05)/.1,(fd-.05)/.1]); return e if tout else np.concatenate([np.ravel(q) for q in r])
def resoudre():
    x0=np.r_[cam0,1.0,.05,.05,PR.ravel()]; q=least_squares(res,x0,x_scale=np.maximum(np.abs(x0),.05),loss='soft_l1',f_scale=2.,max_nfev=800); return q
if __name__=='__main__':
    q=resoudre(); x=q.x; np.save(OUT+'riat_cam.npy',x); print('cout',q.cost,'cam',np.round(x[:7],3),'f %.0f'%np.exp(x[6]),'z0 fleches',np.round(x[7:10],3))
    e=res(x,True); print({k:(np.round(np.mean(e[k]),1),np.round(np.std(e[k]),1)) for k in e if k!='racine BA'},'racine',np.round(e['racine BA'],1))
    X=x[10:].reshape(-1,3); print('fus px'); [print('   %-20s %s'%(k,np.round(a-b,1))) for k,a,b in zip(keys,proj(x[:7],X),UV)]
    print('camera initiale : predictions sur l aile (px - mesure) :',{k:np.round(v,1) if k=='racine BA' else (np.round(np.mean(v),1),np.round(np.std(v),1)) for k,v in res(np.r_[cam0,1.0,.05,.05,PR.ravel()],True).items()})
