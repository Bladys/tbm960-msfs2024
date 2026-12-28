import os,sys; sys.argv=["x"]; sys.path[:0]=["refonte/retours_copie8/porte"]; from cale import *
rng=np.random.default_rng(3); L=[]; import time; t0=time.time()
def vers_r(R):
    t=np.arccos(np.clip((np.trace(R)-1)/2,-1,1)); return np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*np.sin(t)+1e-9)*t
c0=np.array([22.,9,-126])
while time.time()-t0<18:
    az=np.radians(rng.uniform(-75,40)); el=np.radians(rng.uniform(-5,45)); f=rng.uniform(900,3500); di=f*24/1100*rng.uniform(.8,1.3); o=c0+di*np.array([-np.cos(az)*np.cos(el),np.sin(el),np.sin(az)*np.cos(el)]); z=(c0-o)/np.linalg.norm(c0-o); x=np.cross(z,[0,1.,0]); x/=np.linalg.norm(x); y=np.cross(z,x); a=np.radians(rng.uniform(-30,30)); x,y=x*np.cos(a)+y*np.sin(a),y*np.cos(a)-x*np.sin(a)
    try: s=least_squares(res,np.r_[vers_r(np.array([x,y,z])),o,f,585,1290],loss="soft_l1",f_scale=8,x_scale=[.1]*3+[2]*3+[100]*3,max_nfev=80)
    except Exception: continue
    L.append((s.cost,s.x))
L.sort(key=lambda t:t[0]); print(len(L),[round(float(l[0]),1) for l in L[:8]]); w=L[0][1]; np.save("refonte/retours_copie8/porte/cale_"+os.environ["N"]+".npy",w); print("oeil H",w[3:6].round(1),"f",w[6:9].round(0))
for g,e in zip(G,proj(w,P)-U): print("%-14s ecart px %6.1f %6.1f"%(g[0],*e))
