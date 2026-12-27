"""scintille.py [nappes] : faces presque confondues (moins de 0,5 mm, meme sens) entre deux iles : elles scintilleraient dans le jeu"""
import sys, json, numpy as np
f=sys.argv[1] if len(sys.argv)>1 else "nappes.npz"; F=np.load(f); I=json.loads(bytes(F["info"]).decode()); L=[]
for k,m in enumerate(I):
    if "%d_b_q"%k not in F.files or m["noeud"]=="COQ_ARRIERE_PROVISOIRE": continue
    v=F["%d_b_v"%k]*25.4; q=F["%d_b_q"%k]; t=v[np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(n,axis=1); g=a>1e-4; L.append((m["noeud"]+"/"+m["ile"],t[g],n[g]/a[g][:,None],a[g]/2))
R=[]; G=np.array([(1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)])
for i,(na,ta,ma,aa) in enumerate(L):
    P=np.einsum("gk,nkc->ngc",G,ta).reshape(-1,3); M=np.repeat(ma,4,0); W=np.repeat(aa/4,4)
    for j,(nb,tb,mb,ab) in enumerate(L):
        if i==j: continue
        lo,hi=tb.min((0,1))-.5,tb.max((0,1))+.5; s=((P>=lo)&(P<=hi)).all(1)
        if not s.any(): continue
        p,mm,w=P[s],M[s],W[s]; ok=np.zeros(len(p),bool); dm=np.full(len(p),9.)
        for h in range(0,len(p),300):
            x=p[h:h+300]; d=np.einsum("pc,tc->pt",x,mb)-np.einsum("tc,tc->t",tb[:,0],mb)[None]; c=(np.abs(d)<.5)&(mm[h:h+300]@mb.T>.9); pi,ti=np.nonzero(c)
            if not len(pi): continue
            y=x[pi]-d[pi,ti][:,None]*mb[ti]; e=np.stack([np.einsum("ij,ij->i",np.cross(tb[ti,(b+1)%3]-tb[ti,b],y-tb[ti,b]),mb[ti]) for b in range(3)],1); r=(e>=-1e-6).all(1); np.minimum.at(dm,h+pi[r],np.abs(d[pi,ti][r]))
        ok=dm<.5
        if ok.any() and w[ok].sum()>15: R.append((w[ok].sum(),na,nb,np.median(dm[ok])))
for r in sorted(R,reverse=True)[:45]: print("%7.0f mm2  %-34s %-34s ecart %.2f mm"%r)
