exec(open("com.py").read())
vit=K.C("vitre_porte"); c=np.load("axes.npy")[0]; lc=vit.proche(K.vers_carte(c[None])[0])[0][0]
s_=np.load("saillie_v.npy"); vb=s_[0].astype(int); D=s_[1]
q,e=K.vers_carte(V[vb]); lv,dist=vit.proche(q)
far=(D>.3)&(np.abs(lv-lc)>=150)
print("sommets qui s'ecartent de >0.3 mm de l'ebrasement ordinaire hors de +-150 mm :",far.sum(), ("max %.1f mm, x %+.0f..%+.0f, H %s..%s"%(D[far].max(),(lv-lc)[far].min(),(lv-lc)[far].max(),V[vb[far]].min(0).round(1),V[vb[far]].max(0).round(1))) if far.any() else "")
np.save("pv.npy", np.r_[vb[(D>.3)&(np.abs(lv-lc)<150)],vc])
print("zone de la prise H",V[np.load("pv.npy")].min(0).round(2),V[np.load("pv.npy")].max(0).round(2))
