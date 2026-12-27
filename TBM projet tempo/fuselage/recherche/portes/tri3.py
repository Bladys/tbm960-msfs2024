import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from tri2 import *
    from tri2 import back,plan
def px(c,X): 
    u=q.proj(cams[c],np.array([X],float))[0]; return (u*(3.84 if c=='H' else 1)).round(1)
print('closed wedge corner seen in rear photo',px('R',back(w1,o4)),' measured lower end of the fairing cut about (545.5,467)')
onskin('R',(541.7,435.9),'fairing top line at door fwd edge (rear photo)'); onskin('F',(577.3,429.6),'fairing top line at door fwd edge (front photo)')
print('drawing: top line at arm 5.9 Z',round((366.6-435.5)/59.8,3),' door bottom joint Z -1.266')
# door bottom joint seen on the fuselage side ? rear photo : lower aft corner
for nm,u in (('sill, outer lip aft end',(643,456)),('sill plate aft end top',(643,450)),('sill plate fwd end',(550.5,446)),('fairing cut jog',(546,455.5)),('fairing cut start of jog',(541,449))): onskin('R',u,nm)
# wedge edge: other points, step at mid
ws=tri('wedge step (outer edge)',x0=(6.4,1.5,.6),R=(585,275.5),H=(2452,747)); print('   closed',back(ws,o4).round(3))
# wedge root (junction with the door skin edge) at front : front view F(660,268)?; H (2275,690)
wr=tri('wedge front face, inner top corner',x0=(5.95,1.45,.7),F=(655,258),H=(2275,691)); print('   closed',back(wr,o4).round(3))
for i,u in enumerate(((2299,674),(2319.5,689.5),(2358,703.5),(2395.5,716.5),(2459,749.5),(2502.5,770.5))):
    p,d=q.ray(cams['H'],np.array(u,float)/3.84)
    # wedge outer edge line in space from w1 to w2 : nearest point
    e=(w2-w1)/np.linalg.norm(w2-w1); n=np.cross(d,e); n2=np.cross(e,n); t=np.dot(p-w1,n2)/-np.dot(d,n2) if abs(np.dot(d,n2))>1e-9 else 0; X=p+d*t; print('screw',i+1,'along edge from front corner %.3f m, arm %.3f'%(np.dot(X-w1,e),X[0]))
print('wedge outer edge length %.3f'%np.linalg.norm(w2-w1))
# check of handrail stowed ? and key heights above local ground (rear photo)
zn,zl,zr=o4['zn'],o4['zl'],o4['zr']; A=np.array([[2.275,0,1],[5.19,1.937,1],[5.19,-1.937,1]]); g=np.linalg.solve(A,[zn,zl,zr]); G=lambda x,y:g@[x,y,1]
for nm,X in (('bottom tread nosing',(t1+t2)/2),('riser lower edge',(m1+m2)/2),('door free edge fwd',q.cabin(5.9,q.ZL,o4)),('wedge corner (highest point)',w1),('door bottom joint',np.array([6.4,.55,-1.266])),('hinge',np.array([6.4,.33,-.046])),('rail free end',e if len(e)==3 else p)): print('%-30s Z %.3f ground %.3f -> %.2f m above ground (N330KT)'%(nm,X[2],G(X[0],X[1]),X[2]-G(X[0],X[1])))
