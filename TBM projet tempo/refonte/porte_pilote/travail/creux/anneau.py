exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
R=P.trous_(); M=R["anneau"]; print(M.round(3).tolist()); r=P.AN_R
for v in range(0,360,15):
    c,s=math.cos(v*RAD),math.sin(v*RAD); z=np.arange(.2,-1.2,-.01); o=[]
    for k in (r-.02,r-.15,1.0,.93):
        X=(np.c_[np.full(len(z),k*c),np.full(len(z),k*s),z,np.ones(len(z))]@M.T)[:,:3]; f=P.f_bas(X)<0; o.append("%.2f"%z[f.argmax()] if f.any() else "vide")
    X=(np.array([[r*c,r*s,0,1]])@M.T)[0,:3]; print(v,X.round(2),"surface a r-.02, r-.15, 1.0, .93 :",o)
