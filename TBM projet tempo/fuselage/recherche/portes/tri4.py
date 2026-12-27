import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from tri3 import *
print('--- upper strings, deployed')
fl=tri('fwd string lower front end',x0=(6.1,.95,-1.6),R=(552.3,486.6),H=(2212,1432)); al=tri('aft string lower end',x0=(6.5,.95,-1.6),R=(589.3,491),H=(2314,1438))
for nm,u,x in (('fwd string upper end',(557.3,449.5),fl[0]),('aft string upper end',(593.5,451.8),al[0])):
    X=plan('R',u,x,nm); low=fl if 'fwd' in nm else al; d=low-X; print('   length %.3f, angle below horizontal %.1f deg'%(np.linalg.norm(d),np.degrees(np.arctan2(-d[2],d[1]))))
print('--- rear hinge pins of the bottom tread (black brackets)')
b1=tri('fwd hinge pin?',x0=(6.1,.9,-1.7),R=(551.5,489.5),H=(2199,1451)); 
for x in (6.08,6.12): plan('H',(2199,1451),x,'fwd bottom-tread hinge pin on plane arm %.2f'%x)
for x in (6.42,6.46): plan('H',(2302,1451),x,'aft bottom-tread hinge pin on plane arm %.2f'%x)
print('--- bottom tread rear lower corner'); 
for x in (6.10,6.14): plan('H',(2209,1480),x,'bottom tread rear lower corner fwd, plane arm %.2f'%x)
print('--- holes diameter'); 
for (a,b_) in (((2234.5,1418),(2255.5,1418)),): 
    A1=plan('H',a,6.24,'x'); 
f=np.exp(cams['H'][6])*3840; depth=np.linalg.norm(n1*[1,-1,1]-cams['H'][3:6]); print('hole width in photo 20.5 px at %.1f m -> %.3f m (foreshortened by view angle)'%(depth,20.5*depth/f))
hw=tri('x',x0=(6.3,.85,-1.57),R=(567.5,484),H=(2234.6,1417.5)); hw2=tri('x',x0=(6.3,.85,-1.57),R=(574.8,484),H=(2255,1417.5)); print('middle hole diameter about %.3f'%np.linalg.norm(hw-hw2))
print('--- rail'); 
p=tri('rail pivot',R=(545.2,387.9),F=(579.3,381.5),H=(2134.5,1116)); e2=tri('rail free end',x0=(6.2,1,-.8),R=(533.3,416.7),F=(612.8,411),H=(2175.5,1206)); print('angle below horizontal %.1f'%np.degrees(np.arctan2(p[2]-e2[2],e2[1]-p[1])))
print('--- pilot door handle outside, deployed (front photo)'); 
# outer face of the open pilot door: plane through three points of the door, cut by the rays
o=o4; Pq=[q.pilot(*z,o) for z in ((4.637,-.45),(4.637,-.75),(4.0,-.75))]
nn=np.cross((Pq[1]-Pq[0]),(Pq[2]-Pq[0])); nn/=np.linalg.norm(nn)
def ondoor(u,name):
    p0,d=q.ray(cams['F'],np.array(u,float)); X=p0+d*(np.dot(Pq[0]-p0,nn)/np.dot(d,nn)); c=back(X,o,'pil'); print('%-34s open'%name,X.round(3),' closed: arm %.3f Z %.3f'%(c[0],c[2]))
ondoor((459.5,418.5),'lever free tip'); ondoor((467.5,404.5),'lever pivot end'); ondoor((474.5,412.5),'recess aft end'); ondoor((478,433),'aft skin edge low')
print('--- hinges of the pilot door (closed photo EB237554 not posed)')
