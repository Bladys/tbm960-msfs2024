import numpy as np, sys
from scipy.optimize import least_squares
sys.path.insert(0,'.')
import pose4 as q, pose_portes as pp
v0=np.load('pose4.npy')
def run(name,drop=(),wh=None,fs=3,prior=None,sec=None):
    S=[]
    for t,Af,Dd,Pp in SETS0: S.append((t,{k:m for k,m in Af.items() if k not in drop},{k:m for k,m in Dd.items() if k not in drop},{k:m for k,m in Pp.items() if k not in drop}))
    q.SETS=tuple(S)
    old=q.fixe
    if wh is not None:
        def fx(k,o):
            r=old(k,o)
            if k=='NW': return (wh[0],0,o['zn'])
            if k in('ML','MR'): return (wh[1],r[1],r[2])
            return r
        q.fixe=fx
    r=least_squares(q.joint,v0,x_scale=q.SC,loss='soft_l1',f_scale=fs,max_nfev=400); q.fixe=old
    o=dict(zip(q.KEYS,r.x[18:])); Q=[q.cabin(a,q.ZL,o) for a in (5.9,6.986)]
    print('%-34s cost %6.1f phi %.1f psi %.1f kY %.3f dyb %.3f  open fwd left %.3f Z %.3f aft left %.3f Z %.3f  cams %s f %.0f | %s f %.0f'%(name,r.cost,np.degrees(o['phi']),np.degrees(o['psi']),o['kY'],o['dyb'],Q[0][1],Q[0][2],Q[1][1],Q[1][2],r.x[3:6].round(1),np.exp(r.x[6])*1000,r.x[12:15].round(1),np.exp(r.x[15])*1000),flush=True); return r
SETS0=q.SETS
run('base'); run('no wheels',('NW','ML','MR')); run('wheel arms 2.22/5.05',wh=(2.22,5.05)); run('no spinner, fin',('SP','FIN')); run('no wheels, spinner, fin',('NW','ML','MR','SP','FIN')); run('no hooks',('K1','K2','K3')); run('f_scale 1',fs=1); run('no hinge lines',('HM',)); run('no wheels no hooks fs1',('NW','ML','MR','K1','K2','K3'),fs=1)
