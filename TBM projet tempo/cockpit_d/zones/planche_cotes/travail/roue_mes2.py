import io, contextlib, json
with contextlib.redirect_stdout(io.StringIO()): exec(open("frein_03e.py",encoding="utf-8").read().split("for nm,q in CAMS.items():")[0])
q=CAMS["centre libre"]; R0=O.H_de("bas",np.array([-212.4]),np.array([-28.2]),0.0)[0]; t=np.linspace(0,2*np.pi,721); d=np.array([.33,-.17])
P3=lambda a: proj(q,R0+np.c_[-a[:,0],a[:,1],-a[:,2]]/25.4)+d
PE=lambda a: O.proj(O.C["E"],O.Pinv(R0+np.c_[-a[:,0],a[:,1],-a[:,2]]/25.4))
b=np.array([(0,0,20.),(1,0,20.),(0,1,20.),(0,0,21.)]); 
for n,F in (("03e",P3),("E",PE)): J=F(b); print(n,"d/x'",(J[1]-J[0]).round(2),"d/y'",(J[2]-J[0]).round(2),"d/z'",(J[3]-J[0]).round(2))
h=lambda a,b:(400+(a-147)/4.885,100+(b-245)/4.885)
# lectures sur 03e (affichage z_e1) : bande blanche, bord exterieur gauche, haut, bas ; limite bande / joue a mi-hauteur ; joue droite : bord droit (z_e2)
ob=dict(gauche=h(1148,1640)[0],bas=h(1370,1950)[1],haut=h(1400,1312)[1],lim_g=h(1246,1640)[0],lim_h=h(1480,1326)[1],lim_b=h(1435,1920)[1])
ob["droite"]=700+(86-47.5)/4.725; print({k:round(float(v),1) for k,v in ob.items()})
def cer(F,x,yc,zc,r): return F(np.c_[np.full(721,x),yc+r*np.sin(t),zc+r*np.cos(t)])
def res(w):
    x0,yc,zc,b,dd=w; A=cer(P3,x0-b,yc,zc,17.15); B=cer(P3,x0+b,yc,zc,17.15); M=cer(P3,x0,yc,zc,17.5); D=cer(P3,x0+dd,yc,zc,9.0)
    ext=min(A[:,0].min(),M[:,0].min()); return [ext-ob["gauche"],max(A[:,1].max(),M[:,1].max())-ob["bas"],min(A[:,1].min(),M[:,1].min())-ob["haut"],B[:,0].min()-ob["lim_g"],B[:,1].min()-ob["lim_h"],B[:,1].max()-ob["lim_b"]]
for x0 in (0.0,1.0,1.7):
    s=least_squares(lambda w:res([x0,w[0],w[1],w[2],8]),[-6,26,3.5]); print("x' %.1f : yc %.2f zc %.2f demi-bande %.2f ecarts"%(x0,*s.x),np.round(s.fun,1))
