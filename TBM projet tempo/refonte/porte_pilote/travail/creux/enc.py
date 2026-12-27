exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
P.trous_(); z=np.load("haut_m.npz"); V,T=z["V"],z["T"]; ss=np.arange(94,100,.1); cc=au(ss)[0]; r=REL(V); d=((r[:2].T[:,None]-cc[None])**2).sum(2); j=d.argmin(1); s=ss[j]
k=(s>96)&(s<98.6)&(r[3]>-1.75)&(r[2]<-2.3)&(r[2]>-3.7)&(np.sqrt(d.min(1))<2.2); f0=f_haut(V); f1=f_haut(V,1)
for i in np.nonzero(k)[0][np.argsort(s[k])]: print("%5d s %.1f y %.2f a %.2f x %.2f e %.2f d %.2f tl %.2f f %.3f f1 %.3f"%(i,s[i],V[i,1],V[i,2],V[i,0],r[3][i],r[2][i],r[17][i],f0[i],f1[i]))
