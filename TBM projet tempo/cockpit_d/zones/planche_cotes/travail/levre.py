import sys; sys.argv=["apercu.py"]; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src")
import apercu, structure as S, numpy as np, plan as PL
q=np.array(S.ouvertures("bas")[0]); print("ouverture bas : v min %.2f"%q[:,1].min(), "vb", max(q[:,1].min()-3.0,S.V0+.6))
p=S.face_bas(False); V=np.asarray(p.v)
for u0 in (-540,-450,-320,-230,-150,-112,-109,0,109,150,267,300,360,450,530):
    g=[]
    for f in p.f:
        P=V[list(f)]
        if not (P[:,0].min()-1e-6<=u0<=P[:,0].max()+1e-6): continue
        if P[:,1].min()>-60: continue
        # coupe de la face par u=u0 puis par n=-3.5
        s=[]
        for i in range(len(P)):
            a,b=P[i],P[(i+1)%len(P)]
            if (a[0]-u0)*(b[0]-u0)<0: t=(u0-a[0])/(b[0]-a[0]); s.append(a+t*(b-a))
        if len(s)>=2:
            a,b=s[0],s[1]
            if (a[2]+3.5)*(b[2]+3.5)<0: t=(-3.5-a[2])/(b[2]-a[2]); g.append(a[1]+t*(b[1]-a[1]))
    print("u",u0,"dessous a n=-3,5 : v",["%.2f"%x for x in sorted(set(round(x,3) for x in g))])
