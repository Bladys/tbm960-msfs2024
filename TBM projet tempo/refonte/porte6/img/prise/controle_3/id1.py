exec(open("ras.py").read())
S=scene()
im,idb,Z=rend(S,OEIL,CR,f=1.45,taille=(1100,900),soleil=(-.3,.75,.55),etiq=ETIQ,ids=True,ss=1)
for p in ((400,150),(390,135),(700,10),(930,675),(500,400),(640,560),(560,480),(860,500)):
    x,y=p; k=idb[y,x]; fw=unit(CR-OEIL); rt=unit(np.cross(fw,(0,1,0))); up=np.cross(rt,fw); F=1.45*1100
    d=fw+rt*(x+.5-550)/F-up*(y+.5-450)/F; P=OEIL+d*Z[y,x] if np.isfinite(Z[y,x]) else None
    q,e=K.vers_carte(P[None]) if P is not None else (None,None)
    print(p,S[k]["nom"] if k>=0 else None, None if P is None else P.round(2), None if e is None else e.round(1))
