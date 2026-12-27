# aircraft side plane: a = arm aft of datum (m), h = height above the static nose axle (m). All inputs are estimates except the axle arm, actuator CG arm.
import math, random
random.seed(5)
lam=math.radians(15.7); ok=[]
for _ in range(1500000):
    D=random.uniform(.057,.067); Le=10.45*D; Lc=7.35*D
    P=(random.gauss(2.395,.015),random.gauss(.535,.012))
    dx=random.uniform(.03,.13)                                   # further strut extension after take-off
    E=(2.275-dx*math.sin(lam),-dx*math.cos(lam))
    T=(random.uniform(2.30,2.60),random.uniform(.55,.80)); inc=math.radians(random.uniform(-20,40))
    A=(P[0]+Le*math.cos(inc),P[1]+Le*math.sin(inc))
    cg=A[0]-random.uniform(.36,.43)*Le*math.cos(inc)
    if abs(cg-2.800)>.03: continue
    # rotation so that the actuator reaches its closed length: solve for theta (down -> aft -> up)
    r=math.dist(P,T); p0=math.atan2(P[1]-T[1],P[0]-T[0]); R=math.dist(E,T); e0=math.atan2(E[1]-T[1],E[0]-T[0])
    best=None; prev=None
    for i in range(60,141,1):
        t=math.radians(i); Q=(T[0]+r*math.cos(p0+t),T[1]+r*math.sin(p0+t)); f=math.dist(Q,A)-Lc
        if prev is not None and prev>0>=f: best=t; break
        prev=f
    if best is None: continue
    W=(T[0]+R*math.cos(e0+best),T[1]+R*math.sin(e0+best))
    if not .70<=W[1]<=.88: continue
    rear=W[0]+.177
    if rear>3.40 or rear<3.10 or T[1]-P[1]<.08: continue
    ok.append((T[0],T[1],math.degrees(best),W[0],W[1],r,math.degrees(inc),A[0],A[1],D,dx,rear,P[0],P[1]))
print(len(ok),'solutions')
names=['trunnion arm','trunnion height above static axle','rotation deg','wheel arm up','wheel height up','pin radius','actuator incline deg','fixed end arm','fixed end height','D','extension beyond static','tyre rear arm','pin arm','pin height']
for i,n in enumerate(names):
    v=sorted(x[i] for x in ok); m=len(v)
    if m: print('%-36s median %.3f  10%%-90%% %.3f .. %.3f'%(n,v[m//2],v[m//10],v[9*m//10]))
