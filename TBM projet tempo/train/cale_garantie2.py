exec(open("cale_garantie.py").read().split("best=None")[0])
AV=[((-5.5,-30.25,-44.9),(135.5,145),3),((5.95,-30.25,-44.9),(258,141),3),((-6.2,-24,-44.9),(139,89.5),2),((6.2,-24,-44.9),(265,91.5),2),((6.5,-25.15,-88.1),(290,229.5),3),((10.8,-24.45,-62.8),(325,178),2),((7.35,-24.2,-49),(288,118),2),((11.35,-23.9,-49),(329,112),2),((7.75,-24.5,-56),(296,150),3),((5.8,-31.8,-88.0),(307.5,254),4)]
XA=np.array([K.h(*a[0]) for a in AV]); MA=np.array([a[1] for a in AV]); WA=np.array([a[2] for a in AV])
def res(p):
    O=pts(p[7],p[8]); P=proj(p,np.array([o[0] for o in O])); r=(P-np.array([o[1] for o in O]))/np.array([o[2] for o in O])[:,None]; r2=(proj(p,XA)-MA)/WA[:,None]; return np.r_[r.ravel(),r2.ravel(),p[7]/2,p[8]/8]
best=None
for az in (0,10,25,40):
    for el in (-10,0,15,30):
        B=np.array([[1,0,0],[0,-1,0],[0,0,-1.]]); R=Rot.from_euler("yx",[az,el],degrees=True).as_matrix(); R0=B@R
        for d,f in ((30,300),(45,450),(70,700)):
            p0=np.r_[Rot.from_matrix(R0).as_rotvec(),-10,10,d,f,-1,0]; s=least_squares(res,p0,loss="soft_l1",x_scale=np.r_[.1,.1,.1,5,5,10,100,1,5],max_nfev=600)
            if best is None or s.cost<best.cost: best=s
p=best.x; print("cout",best.cost,"f %.1f  compression %.2f  braquage %.1f"%tuple(p[6:9])); R=Rot.from_rotvec(p[:3]).as_matrix(); C=-R.T@p[3:6]; print("camera dans H",np.round(K.t(*C),1))
O=pts(p[7],p[8]); P=proj(p,np.array([o[0] for o in O]))
for (X,m,w),q in zip(O,P): print(np.round(X,2),"mesure",m,"ecart",np.round(q-np.array(m),1))
for a,q in zip(AV,proj(p,XA)): print("avion",a[0],a[1],"ecart",np.round(q-np.array(a[1]),1))
T=K.H2T; RH=R@T[:3,:3]; tH=R@T[:3,3]+p[3:6]; json.dump(dict(R=RH.tolist(),t=tH.tolist(),f=float(p[6]),c=[343.,220.],taille=[686,440],compression=float(p[7]),braquage=float(p[8])),open("cam_garantie.json","w"))
