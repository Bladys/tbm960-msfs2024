exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
S=np.arange(84,108,1.0); q,w,_=au(S)
r=REL(K.point(q+.25*w,-2.8)); out=[]
for i,s in enumerate(S):          # avancee la plus grande de la garniture, toutes profondeurs
    e=np.arange(-2.2,1.5,.02); d=np.arange(-3.7,-1.6,.05); E,D=np.meshgrid(e,d,indexing="ij"); f=f_haut(K.point(np.repeat(q[i:i+1],E.size,0)+E.ravel()[:,None]*w[i],D.ravel()),1).reshape(E.shape); k=np.nonzero((f<0).any(1))[0]; m=k.max(); out.append((e[m],d[(f[m]<0).argmax()]))
o=np.array(out); P2=q+o[:,:1]*w; t=np.diff(P2,axis=0); an=np.unwrap(np.arctan2(t[:,1],t[:,0]))*180/np.pi
for i,s in enumerate(S): print("s %.0f  e %+.2f  d %.2f  lev %+.2f tl %.2f  u,a %.2f %.2f  dir %s"%(s,o[i,0],o[i,1],r[14][i],r[17][i],P2[i,0],P2[i,1],"%.1f"%an[i] if i<len(an) else ""))
