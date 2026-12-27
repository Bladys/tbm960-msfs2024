import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import interieur2 as I
from interieur import *
w,h=1989,930
LED=('ledge at the joint',5.915,.499,-.592)
def solve(PT,tw0,sig=4.,sl=.012):
    def X3(p,v):
        if p[2]=='top': return (p[1],v[10],v[11])
        if p[2]=='led': return (LED[1],LED[2],LED[3])
        return (p[1],liner(p[1],p[2],v[12] if 'win' in p[0] else v[9]),p[2])
    def res(v,log=None):
        U=proj(v[:9],np.array([X3(p,v) for p in PT]),w,h); r=[]
        for p,u in zip(PT,U):
            if 'x' in p[5]: r.append((u[0]-p[3])/sig)
            if 'y' in p[5]: r.append((u[1]-p[4])/sig)
            if log is not None: log.append('%s(%s)'%(p[0],','.join('%.0f'%d for d,k in ((u[0]-p[3],'x'),(u[1]-p[4],'y')) if k in p[5])))
        return np.array(r+[v[7]/15,v[8]/200,(v[9]-.045)/.015,(v[10]-.31)/.03,(v[11]+.085)/.03,(v[12]-tw0)/.015])
    best=None
    for x0,f in ((3.6,1000),(4.2,900),(4.8,800)):
        R=look(np.array([x0,0,-.45]),(6.8,0,-.55)); c0=np.r_[Rot.from_matrix(R).as_rotvec(),x0,0,-.45,np.log(f/1000),0,0,.045,.31,-.085,tw0]
        r=least_squares(res,c0,x_scale=[.02]*3+[.2]*3+[.1,5,50,.01,.02,.02,.01],loss='soft_l1',f_scale=2,max_nfev=300)
        if best is None or r.cost<best.cost: best=r
    v=best.x; log=[]; res(v,log); return v,best.cost,log
HOL=[('holeF1',5.993,-.592,1501,628,'xy'),('holeF2',6.079,-.598,1463.5,620,'xy')]; L=[('ledge',0,'led',1487,678,'xy')]
STR=(('fwd string top',(1431,739),6.04),('fwd string kink',(1428,797),6.04),('fwd string lowest visible',(1433,930),6.04),('aft string top',(1313,663),6.42),('aft string low visible',(1316,752),6.42),('ledge front edge above the stairs',(1400,664),6.10),('pull',(1390,745),6.10))
O=[]
for nm,PT in (('no next window',I.WIN+HOL+I.HM+I.HND+I.onjoint()+I.TOP+L),('all',I.WIN+HOL+I.HM+I.HND+I.onjoint()+I.TOP+I.NXT+L),('no top',I.WIN+HOL+I.HM+I.HND+I.onjoint()+L),('holes top ledge',HOL+I.HND+I.onjoint()+I.TOP+L)):
    v,c,log=solve(PT,.02); print('==',nm,'cost %.1f cam arm %.2f right %.2f Z %.2f f %.0f t %.3f'%(c,v[3],v[4],v[5],np.exp(v[6])*1000,v[9])); print('   ',' '.join(log)); row=[]
    for n,u,a in STR:
        p,d=ray(v[:9],u,w,h); X=p+d*((a-p[0])/d[0]); row+=[X[1],X[2]]
    O.append(row); print('   ',' | '.join('%s %.3f/%.3f'%(n,row[2*i],row[2*i+1]) for i,(n,_,_) in enumerate(STR)))
O=np.array(O); print('MEAN',' | '.join('%s left %.3f+-%.3f Z %.3f+-%.3f'%(n,O[:,2*i].mean(),O[:,2*i].std(),O[:,2*i+1].mean(),O[:,2*i+1].std()) for i,(n,_,_) in enumerate(STR)))
P1=np.array([.942,-1.62])
for zt in (-.72,-.76):
    for lt in (.47,.50,.53):
        P2=np.array([lt,zt]); m=(P1+P2)/2; d=P2-P1; n=np.array([d[1],-d[0]]); n/=np.linalg.norm(n); out=[]
        for hl in (.52,.55):
            s=(hl-m[0])/n[0]; Hh=m+s*n; a=np.degrees(np.arctan2(*(P2-Hh)[::-1])-np.arctan2(*(P1-Hh)[::-1])); out.append('hinge %.2f/%.3f angle %.0f radius %.3f'%(Hh[0],Hh[1],a,np.linalg.norm(P1-Hh)))
        print('string end stowed %.2f/%.2f :'%(lt,zt),' ; '.join(out))
