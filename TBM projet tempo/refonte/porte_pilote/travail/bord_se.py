exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
B=json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/bord_porte.json")); A=np.array(B["arete"])
R_=REL.__globals__["Relief"]; r=REL(A); x=_REL[0].inverse(A) if "_REL" in globals() else P._REL[0].inverse(A)
q=x[:,:2]; s=LS[((q[:,None]-CF)**2).sum(2).argmin(1)]; e=T.distance(q,CE)*np.where(T.dedans(q,CE),-1,1)
s=np.maximum.accumulate(s[::-1]); e=e[::-1]; p=-x[::-1,2]; g=np.arange(np.ceil(s[0]*2)/2,s[-1],.5); g=np.r_[s[0],g,s[-1]]
f=lambda v:np.array([v[np.abs(s-a)<=max(.15,np.abs(s-a).min())].mean() for a in g]); T_=np.c_[g,f(e),f(p)]; print(np.round(T_,3)[::4]); np.save("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/bord_se.npy",T_)
