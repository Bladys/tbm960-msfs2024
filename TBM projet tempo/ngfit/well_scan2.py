import numpy as np, warnings, time
warnings.filterwarnings('ignore')
from well_init import build,N,T,pp
from fba import FBA
t0=time.time(); res=[]
for ta,tb in((407.6,412.94),(408.0,413.14),(410.0,412.94),(407.2,411.0),(407.06,412.4),(409.0,413.34),(406.9,408.0),(407.2,413.51)):
    for f0 in(900,1100,1300,1550):
        for k1 in(0.,-.12):
            try:
                cams,X,I,ci,pi,uv,info=build(f0,ta,tb,seed=1,k1=k1); ba=FBA(ci,pi,uv,pp,free=(0,0,0),hub=3.0); c,x,ii=ba.run(cams,X,I,itn=30); e=np.linalg.norm(ba.res(c,x,ii),axis=1); res.append((np.median(e),ba.C,ta,tb,f0,k1,info,c,x))
            except Exception as ex: pass
    print(ta,tb,'%.0f s'%(time.time()-t0),min(res,key=lambda r:r[0])[:7],flush=True)
    if time.time()-t0>330: break
res.sort(key=lambda r:r[0])
best=None
for r in res[:8]:
    ba=FBA(ci,pi,uv,pp,free=(1,0,0),hub=2.0,fp=(1240,400)); c,x,ii=ba.run(r[7],r[8],np.array([r[4],r[5],0.]),itn=80)
    b2=FBA(ci,pi,uv,pp,free=(1,1,1),hub=1.5,fp=(1240,400)); c,x,ii=b2.run(c,x,ii,itn=120); e=np.linalg.norm(b2.res(c,x,ii),axis=1)
    print(r[2:6],'start med %.2f'%r[0],'-> cost %.0f'%b2.C,ii.round(4),'median %.2f rms %.2f'%(np.median(e),np.sqrt(np.mean(e**2))),flush=True)
    if best is None or b2.C<best[0]: best=(b2.C,c,x,ii); np.savez('well/ba0.npz',cams=c,X=x,I=ii,N=np.array(N),T=np.array(T),ci=ci,pi=pi,uv=uv)
