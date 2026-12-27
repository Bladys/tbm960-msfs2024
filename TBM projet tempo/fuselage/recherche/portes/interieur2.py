import numpy as np, io, contextlib
from interieur import *
w,h=1989,930
def solve(PT,tw0,starts=((3.6,1000),(4.2,900),(4.8,800),(5.1,700)),pan=False,sig=5.):
    def X3(p,v):
        if p[2]=='top': return (p[1],v[10],v[11])
        return (p[1],liner(p[1],p[2],v[12] if 'win' in p[0] else v[9]),p[2])
    def res(v,log=None):
        U=proj(v[:9],np.array([X3(p,v) for p in PT]),w,h); r=[]
        for p,u in zip(PT,U):
            if 'x' in p[5]: r.append((u[0]-p[3])/sig)
            if 'y' in p[5]: r.append((u[1]-p[4])/sig)
            if log is not None: log.append('%s(%s)'%(p[0],','.join('%.0f'%d for d,k in ((u[0]-p[3],'x'),(u[1]-p[4],'y')) if k in p[5])))
        return np.array(r+[v[7]/15,v[8]/200,(v[9]-.045)/.01,(v[10]-.31)/.02,(v[11]+.085)/.02,(v[12]-tw0)/.01])
    best=None
    for x0,f in starts:
        R=look(np.array([x0,0,-.45]),(6.8,0,-.55)); c0=np.r_[Rot.from_matrix(R).as_rotvec(),x0,0,-.45,np.log(f/1000),0,0,.045,.31,-.085,tw0]
        r=least_squares(res,c0,x_scale=[.02]*3+[.2]*3+[.1,5,50,.01,.02,.02,.01],loss='soft_l1',f_scale=2,max_nfev=400)
        if best is None or r.cost<best.cost: best=r
    v=best.x; log=[]; res(v,log); return v,best.cost,log
WIN=[('win aft edge',6.500,-.335,1328,418,'x'),('win aft edge hi',6.500,-.25,1314,378,'x'),('win aft edge lo',6.500,-.42,1339,460,'x'),('win fwd edge',6.225,-.335,1388,415,'x'),('win fwd lo',6.225,-.42,1401.5,470,'x'),('win fwd hi',6.225,-.25,1366,365,'x')]
HOL=[('holeF1',6.000,-.581,1501,628,'xy'),('holeF2',6.086,-.589,1463.5,620,'xy')]; HM=[('hole mid',6.613,-.583,1297,562,'xy'),('hole aft',6.93,-.586,1249,550,'xy')]
HND=[('handle shaft',6.482,-.579,1335,574,'xy')]
def onjoint():                                        # points of the curved joint: use heights as free matches -> keep only the end near the ledge
    return [('joint low',5.900,-.613,1555,664,'xy')]
TOP=[('top joint fwd corner',5.900,'top',1286,174,'xy'),('top joint aft corner',6.990,'top',1138,318,'xy')]
NXT=[('next win aft edge',5.731,-.335,1720,360,'x'),('next win aft lo',5.731,-.42,1745,455,'x')]
STR=(('fwd string top',(1431,739),6.112),('fwd string kink',(1428,797),6.112),('fwd string lowest visible',(1433,930),6.112),('aft string top',(1313,663),6.489),('aft string low visible',(1316,752),6.489),('panel seam fwd end',(1425,925),6.13),('ledge inner edge at fwd string',(1421,672),6.112),('ledge at joint',(1487,691),5.95))
OUT=[]
for nm,PT in (('all',WIN+HOL+HM+HND+onjoint()+TOP+NXT),('no next window',WIN+HOL+HM+HND+onjoint()+TOP),('no top',WIN+HOL+HM+HND+onjoint()+NXT),('no mid/aft holes',WIN+HOL+HND+onjoint()+TOP+NXT),('no windows',HOL+HM+HND+onjoint()+TOP)):
    for tw in (.015,.03):
        v,c,log=solve(PT,tw); print('==',nm,'tw %.3f cost %.1f cam arm %.2f right %.2f Z %.2f f %.0f dcy %.0f t %.3f'%(tw,c,v[3],v[4],v[5],np.exp(v[6])*1000,v[8],v[9])); print('   ',' '.join(log)); row=[]
        for n,u,a in STR:
            p,d=ray(v[:9],u,w,h); X=p+d*((a-p[0])/d[0]); row+=[X[1],X[2]]
        OUT.append(row); print('   ',' | '.join('%s %.3f/%.3f'%(n,row[2*i],row[2*i+1]) for i,(n,_,_) in enumerate(STR)))
O=np.array(OUT); print('MEDIAN',' | '.join('%s left %.3f+-%.3f Z %.3f+-%.3f'%(n,np.median(O[:,2*i]),O[:,2*i].std(),np.median(O[:,2*i+1]),O[:,2*i+1].std()) for i,(n,_,_) in enumerate(STR)))
