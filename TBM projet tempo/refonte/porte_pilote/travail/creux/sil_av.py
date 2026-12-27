exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
VUES={"coinav":((8,14,-122),(23,13,-116.5),40),"siege":((2,14,-128),(22,12,-117),50)}
S=np.arange(92,103,.33); q,w,_=au(S); e=np.arange(-2.4,.8,.04); d=np.arange(-4.0,-1.2,.1); E,D=np.meshgrid(e,d,indexing="ij"); PT=[];SS=[]
for i,s in enumerate(S):
    f=f_haut(K.point(np.repeat(q[i:i+1],E.size,0)+E.ravel()[:,None]*w[i],D.ravel()),1).reshape(E.shape); m=(f<0); 
    for j in range(len(d)):
        k=np.nonzero(m[:,j])[0]
        if len(k): a=k.max(); fa,fb=f[a,j],f[min(a+1,len(e)-1),j]; PT.append(K.point(q[i:i+1]+(e[a]+.04*(-fa)/max(fb-fa,1e-6))*w[i],np.array([d[j]]))[0]); SS.append((s,e[a],d[j]))
PT=np.array(PT); SS=np.array(SS)
for n,(o,c,ch) in VUES.items():
    o,c=np.array(o,float),np.array(c,float); nn=lambda v: v/np.linalg.norm(v); z=nn(c-o); r=nn(np.cross(z,[0,1.0,0])); 
    if r[2]<0: r=-r
    h=np.cross(r,z); h=h if h[1]>0 else -h; X=PT-o; Z=X@z; u=(X@r)/Z; v=(X@h)/Z; L=[]
    for vv in np.arange(v.min(),v.max(),.02):
        k=np.abs(v-vv)<.012
        if k.any(): j=np.nonzero(k)[0][u[k].argmax()]; L.append((u[j],v[j],*SS[j],Z[j]))
    print(n)
    for l in L: print("  u %.4f v %.4f s %.2f e %.2f d %.2f"%tuple(l[:5]))
