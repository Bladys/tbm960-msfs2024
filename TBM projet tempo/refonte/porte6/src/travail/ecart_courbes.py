import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import numpy as np, peau as K, itertools
F=[n for n in K.NOMS if K.C(n).ferme and not n.startswith("panneau")]
for a,b in itertools.combinations(F,2):
    A,B=K.C(a),K.C(b)
    if A.q[:,0].mean()*B.q[:,0].mean()<0 or abs(A.q[:,1].mean()-B.q[:,1].mean())>30: continue
    d=B.proche(A.q[::25])[1]
    if d.min()<60: print("%-14s %-14s %.1f mm (%.1f)"%(a,b,np.abs(d).min(),d.min()))
c=K.C("porte_pilote").decale(-2); l=c.stations(40); V=np.concatenate([c.p(l,e) for e in (0,-10)]); R,T=K.degagement(V,"PORTE_PILOTE",detail=True); i=np.argsort(R)[:6]; print("porte pilote passage mini mm",[(round(float(R[k]),1),float(T[k]),V[k].round(1).tolist()) for k in i])
c=K.C("porte_cabine").decale(-2); V=c.p(c.stations(60)); V=V[V[:,1]>-15]; R,T=K.degagement(V,"PORTE_CABINE",detail=True); i=np.argsort(R)[:6]; print("porte cabine passage mini mm",[(round(float(R[k]),1),float(T[k]),V[k].round(1).tolist()) for k in i])
