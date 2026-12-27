import numpy as np, warnings, time
warnings.filterwarnings('ignore')
from fba import FBA
Z=np.load('well/ba0.npz'); print('loaded I',Z['I'])
from well_init import build,N,T,pp
t0=time.time()
if abs(Z['I'][0]-785)<30: c,x,ii=Z['cams'],Z['X'],Z['I']; ci,pi,uv=Z['ci'],Z['pi'],Z['uv']
else:
    from ba import BA
    c,x,I,ci,pi,uv,info=build(900,409.0,413.34,seed=0); b=BA(ci,pi,uv,pp,free=(0,0,0),hub=3.); c,x,ii=b.run(c,x,I,itn=25); b=BA(ci,pi,uv,pp,free=(1,0,0),hub=2.); c,x,ii=b.run(c,x,ii,itn=40); b=BA(ci,pi,uv,pp,hub=1.5); c,x,ii=b.run(c,x,ii,itn=60)
    print('rebuilt',b.C,ii,'%.0f s'%(time.time()-t0))
keep=np.ones(len(ci),bool)
for rnd,hub in enumerate((1.5,1.0,.7,.5,.5)):
    ba=FBA(ci[keep],pi[keep],uv[keep],pp,hub=hub); c,x,ii=ba.run(c,x,ii,itn=80)
    full=FBA(ci,pi,uv,pp); e=np.linalg.norm(full.res(c,x,ii),axis=1); th=max(3*np.median(e[keep])*1.5,1.5); keep=e<th
    print(rnd,'cost %.0f'%ba.C,ii.round(4),'median %.2f rms %.2f'%(np.median(e[keep]),np.sqrt(np.mean(e[keep]**2))),'kept %d/%d th %.2f'%(keep.sum(),len(keep),th),'%.0f s'%(time.time()-t0),flush=True)
np.savez('well/ba1.npz',cams=c,X=x,I=ii,N=np.array(N),T=np.array(T),ci=ci,pi=pi,uv=uv,keep=keep)
for j,n in enumerate(N):
    m=pi==j; print('%s:%d/%d:%.1f'%(n,(keep&m).sum(),m.sum(),np.median(e[m])),end=' ')
print()
for i in range(len(T)):
    m=ci==i; print('%.2f:%d/%d:%.1f'%(T[i],(keep&m).sum(),m.sum(),np.median(e[m])),end=' ')
