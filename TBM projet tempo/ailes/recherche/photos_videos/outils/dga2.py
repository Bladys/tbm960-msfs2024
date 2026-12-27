"""variant : winglet corners known too (official span), robust weights ; checks of the scale"""
import dga as D; from dga import *
import sys
var=sys.argv[1] if len(sys.argv)>1 else 'A'
zb=.955+6.0805*np.tan(np.radians(6.5))+.526
if var in('A','B'):
    for s,sg in (('D',1),('G',-1)):
        D.REF['wingletBF'+s]=((5.790,sg*6.405,zb),(.025,.015,.04))
        if s=='D': D.REF['wingletBA'+s]=((5.549,sg*6.405,zb),(.03,.015,.04))
    D.O['wingletBFG']={6:(761.7,214.2,1)}
if var=='B':
    # tail tips free : test of the scale by the wing only
    for n in ('stabG','stabD'): D.REF[n]=(D.REF[n][0],(.2,.2,.05))
if var=='C':
    for n in ('stabG','stabD'): D.REF[n]=(D.REF[n][0],(.2,.2,.05))
D.N[:]=list(D.O); D.PR=np.array([[*(D.REF[n][0][:2] if n in D.REF else (0,0)),(D.REF[n][0][2] if n in D.REF and D.REF[n][0][2] is not None else 1.3)] for n in D.N])
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): q,R5,R6=trouve()
x=q.x; np.savez('dga_%s.npz'%var,x=x,R5=R5,R6=R6,N=np.array(D.N)); nc=D.nc
print('variant',var,'cost %.1f'%q.cost)
for k,c in ((5,x[:nc]),(6,x[nc:2*nc])): print(' cam',k,'C',np.round(c[:3],2),'F %.0f pp %.0f %.0f k1 %.3f'%(np.exp(c[6]),c[7],c[8],c[9]))
print(' z0 %.3f flex L %.3f R %.3f'%tuple(x[2*nc:2*nc+3])); X=x[2*nc+3:].reshape(-1,3); dd=res(x,R5,R6,True)
for i,n in enumerate(D.N): print('%-10s arm %.3f Y %+.3f z %.3f  px %s %s'%(n,*X[i],{k:np.round(v,1).tolist() for k,v in dd[n].items()},('ref %s'%np.round(np.array([a if a is not None else np.nan for a in D.REF[n][0]]),3)) if n in D.REF else ''))
