import sys; src=open(sys.argv[2]+"/n2pd.py",encoding="utf-8").read(); i=src.index("best=None"); exec(src[:i].replace("exec(open(sys.argv[2]+\"/cam.py\",encoding=\"utf-8\").read())","exec(open(sys.argv[2]+'/cam.py',encoding='utf-8').read())"))
print("BOUDIN_H(230.7)",G.BOUDIN_H(230.7),"BOUDIN_B",G.BOUDIN_B(230.7))
coin3=G.peau(230.7,float(G.BOUDIN_H(230.7)),"h"); coin3b=G.peau(230.7,float(G.BOUDIN_B(230.7)),"b"); coinb=(336,843)
haut=np.array([(600,484),(800,461),(1000,437),(1200,424),(1400,429),(1600,434),(1800,437)]); bas=np.array([(1500,858),(1700,859),(1850,858)])
qs=np.arange(226,256,.5); vs=np.linspace(-14,14,57); QG,VG=np.meshgrid(qs,vs,indexing="ij"); GR3=S.PEAU.point(np.stack([-QG.ravel(),VG.ravel()],1)).reshape(QG.shape+(3,))
def env(c):
    I=proj(c,GR3.reshape(-1,3),W).reshape(QG.shape+(2,)); out=[]
    def ligne(X,s):          # enveloppe : chaque courbe a v constant interpolee en x image
        Y=[]
        for j in range(len(vs)):
            x,y=I[:,j,0],I[:,j,1]; o=np.argsort(x); Y.append(np.interp(X,x[o],y[o]))
        Y=np.array(Y); return (Y.min(0) if s<0 else Y.max(0))
    return ligne(haut[:,0],-1)-haut[:,1], ligne(bas[:,0],1)-bas[:,1]
def res2(p,detail=False,priorS=1.0):
    c,vb,sv,vj,qj,P,N=depaq(p); r=[]; pj=lambda X: proj(c,X,W)
    r.append((pj(S.PEAU.point(np.stack([np.full(nb,-230.7),vb],1)))-boud).ravel()/3); r.append((pj(coin3)-np.array(coinh)).ravel()/6); r.append((pj(coin3b)-np.array(coinb)).ravel()/10)
    r.append((pj(S.PEAU.point(sv))-np.array([v[0] for v in vis])).ravel()/3); r.append(((sv-uv0)/np.array([.5,.7])).ravel())
    r.append((pj(S.PEAU.point(np.stack([np.full(nj,-qj),vj],1)))-joint_i).ravel()/6); r.append([(qj-233.7)/.5])
    R,o=poseP(P); r.append((pj(Lp@R.T+o)-ph).ravel()/3); r.append([(P[3]-math.radians(7.5))/math.radians(3),(P[4]+math.radians(2.5))/math.radians(2),P[5]/math.radians(2)])
    R,o=poseN(N); r.append((pj(Ln@R.T+o)-In).ravel()/3); r.append(N[3:]/math.radians(10))
    r.append([(c[6]-8.0)/1.0]); h,b=env(c); r.append(h/5); r.append(b/8)
    if detail:
        for n,a in zip("boud coinH coinB vis prior joint qj phare angP nav angN f haut bas".split(),r): print("%6s"%n,np.round(np.asarray(a),2)[:40])
    return np.concatenate([np.asarray(a,float).ravel() for a in r])
best=None
for az,D,el in ((40,40,2),(30,60,4),(50,30,0)):
        ce=np.array([238.5,3.3,-138.5]); d=np.array([math.sin(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)),math.cos(math.radians(az))*math.cos(math.radians(el))]); C=ce+D*d; f=1070/(12/D)
        p0=np.concatenate([regarde(C,ce),C,[math.log(f)],np.linspace(-3,6,nb),uv0.ravel(),np.linspace(-5,5,nj),[233.7],[237.6,3.2,-141,math.radians(7.5),math.radians(-2.5),0],[240.6,3.4,-141.5,0,0,0]])
        q=least_squares(res2,p0,loss="soft_l1",max_nfev=200); print(az,D,el,"cout %.1f"%q.cost)
        if best is None or q.cost<best.cost: best=q
p=best.x; c,vb,sv,vj,qj,P,N=depaq(p); res2(p,True)
R=Ro.from_rotvec(c[:3]).as_matrix(); print("camera C",c[3:6],"f",math.exp(c[6]),"axe",R[2],"droite",R[0])
print("phare centre",P[:3],"lacet %.1f site %.1f roulis %.1f"%tuple(np.degrees(P[3:]))); Rp,o=poseP(P); print("bouts",(np.array([[-2.697,0,0],[2.697,0,0]])@Rp.T+o)); print("nav base avant",N[:3],"rot",np.degrees(N[3:])); Rn,o=poseN(N); print("nav onglet",Rn@np.array([3.8,0,2.33])+o, "haut plaque inclinee",Rn@np.array([1.44,0,1.85])+o)
print("vis (x,a)",np.c_[S.PEAU.point(sv)[:,[0,2]]]); print("qj",qj)
json.dump(dict(c=c.tolist(),W=W,P=P.tolist(),N=N.tolist()),open(sys.argv[2]+"/n2pd.json","w"))
