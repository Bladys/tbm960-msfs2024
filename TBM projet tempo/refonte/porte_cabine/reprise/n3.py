exec(open("n2.py",encoding="utf8").read())
P._CYL[:]=P._logements(); P._BOUR[:]=[P._bourrelet()]
X=np.arange(21,24.6,.1)
for a in (-229.,-233.):
  for y in (0.,2.,3.,4.5,5.3,6.5):
    q=np.c_[X,np.full(len(X),y),np.full(len(X),a)]; f=P.champ_bosse(q); print(a,y,"fond",float(P.fond_poche(y,a)),"d-1.3 x=",float(P.x_peau(y,a)-1.3/P.n_x(y,a)),"plein:",["%.1f"%v for v,g in zip(X,f) if g<0][::3])
print("_a_ar",[(y,round(float(P._a_ar(y)),2)) for y in (-15,-14,-13,-12,-11,-10,-8)])
print("cadre int VITRE")
