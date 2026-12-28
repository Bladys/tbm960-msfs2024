import sys,os; V=sys.argv[1] if len(sys.argv)>1 else "0"; sys.argv=["x"]; sys.path[:0]=["refonte/retours_copie8/porte"]; from cale3 import *
import cale3; rng=np.random.default_rng(int(V)+10)
U2n=np.array([(662,922),(1048,535),(1228,440),(800,752),(1190,562)],float); P2n=P2[:5]; W2n=W2[:5]
uc=np.array([(200,965),(300,892),(400,828),(540,735),(680,640),(800,573),(930,505),(1060,432),(1150,378)],float)
uj=np.array([(100,642),(300,563),(480,500),(700,425),(900,352),(1050,297),(1090,262),(1108,200),(1108,165),(1085,140),(1000,75),(950,40)],float)
def res(w): return np.r_[((proj(w,P2n)-U2n)*W2n[:,None]).ravel(),(d(w,Ce,uc)*.6).ravel(),(d(w,Jo,uj)*.6).ravel(),(w[7]-720)/100,(w[8]-681)/100,(w[6]-1300)/500]
if __name__=="__main__":
    L=[]; t0=time.time(); c0=np.array([22.,8,-128])
    while time.time()-t0<35:
        az=np.radians(rng.uniform(-10,75)); el=np.radians(rng.uniform(0,60)); f=rng.uniform(800,2500); di=f*28/1300*rng.uniform(.8,1.3); o=c0+di*np.array([-np.cos(az)*np.cos(el),np.sin(el),-np.sin(az)*np.cos(el)]); z=(c0-o)/np.linalg.norm(c0-o); x=np.cross(z,[0,1.,0]); x/=np.linalg.norm(x); y=np.cross(z,x); a=np.radians(rng.uniform(-30,30)); x,y=x*np.cos(a)+y*np.sin(a),y*np.cos(a)-x*np.sin(a)
        try: s=least_squares(res,np.r_[vers_r(np.array([x,y,z])),o,f,720,681],loss="soft_l1",f_scale=8,x_scale=[.1]*3+[2]*3+[100]*3,max_nfev=60)
        except Exception: continue
        L.append((s.cost,s.x))
    L.sort(key=lambda t:t[0]); print(len(L),[round(float(l[0]),1) for l in L[:6]]); w=L[0][1]; np.save("refonte/retours_copie8/porte/cale964_%s.npy"%V,w); print("oeil H",w[3:6].round(1),"f",w[6:9].round(0))
    for g,e in zip(G2,proj(w,P2n)-U2n): print("%-10s %6.1f %6.1f"%(g[0],*e))
    for n,C,u in (("ceinture",Ce,uc),("joint glace",Jo,uj)): print(n,np.linalg.norm(d(w,C,u),axis=1).round(0))
