import numpy as np, warnings
warnings.filterwarnings('ignore')
from well_init import build,N,T,pp
from ba import BA
res=[]
for ta,tb in((407.6,412.94),(408.0,413.14),(410.0,412.94),(407.2,411.0),(407.06,412.4),(409.0,413.34)):
    for f0 in(900,1100,1300,1550,1850):
        for seed in(0,1):
            try:
                cams,X,I,ci,pi,uv,info=build(f0,ta,tb,seed=seed)
                ba=BA(ci,pi,uv,pp,free=(0,0,0),hub=3.0); c,x,ii=ba.run(cams,X,I,itn=25); C1=ba.C
                e=np.linalg.norm(ba.res(c,x,ii),axis=1); res.append((np.median(e),C1,ta,tb,f0,seed,info,c,x))
            except Exception as ex: pass
res.sort(key=lambda r:r[0])
for r in res[:14]: print('med %.2f cost %.0f'%r[:2],r[2:7])
best=None
for r in res[:6]:
    ba=BA(ci,pi,uv,pp,free=(1,0,0),hub=2.0); c,x,ii=ba.run(r[7],r[8],np.array([r[4],0,0.]),itn=60)
    ba2=BA(ci,pi,uv,pp,free=(1,1,1),hub=1.5); c,x,ii=ba2.run(c,x,ii,itn=80); e=np.linalg.norm(ba2.res(c,x,ii),axis=1)
    print(r[2:6],'-> cost %.0f'%ba2.C,ii.round(4),'median %.2f rms %.2f'%(np.median(e),np.sqrt(np.mean(e**2))))
    if best is None or ba2.C<best[0]: best=(ba2.C,c,x,ii)
np.savez('well/ba0.npz',cams=best[1],X=best[2],I=best[3],N=np.array(N),T=np.array(T),ci=ci,pi=pi,uv=uv)
