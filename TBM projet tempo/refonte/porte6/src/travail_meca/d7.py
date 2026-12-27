import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
src=open(T+"refonte/porte6/src/travail_meca/fentes.py",encoding="utf-8").read(); src=src[:src.index("def passe")]; exec(src)
g="PORTE_PILOTE"; K=Z.K; from collections import Counter; C=Counter(); ex=[]
for l in np.arange(250,700,5.):
    w=float(Z.TR_.w(l)); P=Z.TR_.p(l,w+12)[0]; M=Z.TR_.M(l,w-1)
    for b in((0,0),(.8,0),(-.8,0),(0,.8),(0,-.8)):
        d=-(M[:3,2]+M[:3,0]*b[0]+M[:3,1]*b[1]); d/=np.linalg.norm(d); O=P-d*.55
        if not tir(B[g],O,d,.55+80/25.4):
            C[b]+=1
            if len(ex)<4:
                for n,X in(("O",O),("P",P),("P+20",P+d*20/25.4),("P+60",P+d*60/25.4)): q=K.vers_carte(X[None],"X"); q=np.asarray(q[0] if isinstance(q,tuple) else q)[:,:2]; k,e=K.verre("porte_pilote").proche(q); S=K.exterieur(q,0.); Nn=S-K.exterieur(q,10.); ex.append((l,b,n,"e",(e*(1 if abs(e).max()>12 else 25.4)).round(1),"sous la peau",(-((X-S)*Nn).sum(1)/np.linalg.norm(Nn,axis=1)*25.4).round(1)))
print(C); [print(x) for x in ex]
