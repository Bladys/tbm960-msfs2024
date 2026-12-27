exec(open("com.py").read())
P=V[rim]; c=P.mean(0); U,S,Vt=np.linalg.svd(P-c); ea,eb,n=Vt
if ea@(V[T[ie]].reshape(-1,3)[:,:].mean(0)*0+np.array([-.2,.55,-.8]))<0: ea=-ea
# normale vers l'exterieur du creux : opposee aux sommets du fond
W=V[vc]
if ((W-c)@n).mean()>0: n=-n
eb=np.cross(n,ea)
a=(P-c)@ea*MM; b=(P-c)@eb*MM; h=(P-c)@n*MM
print("rim sommets",len(rim)," centre H",c.round(2))
print("ouverture : longueur %.1f  largeur %.1f  (ecart au plan du contour %.1f / %.1f mm)"%(np.ptp(a),np.ptp(b),h.min(),h.max()))
# largeur aux differentes places
for x in (-30,-15,0,15,30):
    s=abs(a-x)<6
    if s.sum()>1: print("   largeur a %+d : %.1f"%(x,np.ptp(b[s])))
dep=-((W-c)@n)*MM; print("profondeur sous le plan du contour : %.1f mm"%dep.max())
# longueur et largeur totales du creux (poche)
print("poche : long %.1f larg %.1f"%(np.ptp((W-c)@ea)*MM,np.ptp((W-c)@eb)*MM))
np.save("axes.npy",np.stack([c,ea,eb,n]))
# normale de l'ouverture contre la glace
q,e=K.vers_carte(c[None]); nin=K.normale(q,K._CX)[0]; nout=-nin
g=K.verre("vitre_porte"); Gq=g.a(g.stations(20)); GP=K.exterieur(Gq,9.2); gc=GP.mean(0)
# normale de la glace (plan moyen)
_,_,gv=np.linalg.svd(GP-gc); gn=gv[2]; gn=gn if gn@nout>0 else -gn
to=unit(gc-c)
ang=lambda u,v: np.degrees(np.arccos(np.clip(u@v,-1,1)))
print("normale ouverture (H)",n.round(3))
print(" angle avec normale exterieure locale de la peau : %.1f deg ; avec normale moyenne de la glace (dehors) %.1f"%(ang(n,nout),ang(n,gn)))
print(" angle avec direction creux->centre de la glace : %.1f deg ; centre glace H %s"%(ang(n,to),gc.round(1)))
ti=unit(to-(to@nout)*nout)
print(" composantes : dehors %.2f ; vers le milieu de la vitre (dans la paroi) %.2f ; reste %.2f"%(n@nout,n@ti,np.sqrt(max(0,1-(n@nout)**2-(n@ti)**2))))
# normale cabine locale
qa=K.normale(q)[0]; print(" angle avec normale cabine %.1f deg (90 = de cote)"%ang(n,qa))
# surface du bossage autour du contour : normale moyenne
tri=T[ie]; Q=V[tri]; cen=Q.mean(1); fn=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]); ar=np.linalg.norm(fn,axis=1)
dd,_=cKDTree(P).query(cen); s=dd*MM<5; nf=unit(fn[s].sum(0)); print(" facette portant le creux (faces a moins de 5 mm du contour) : angle/normale cabine %.1f ; /dehors %.1f ; /vers centre glace %.1f"%(ang(nf,qa),ang(nf,nout),ang(nf,to)))
# distances
qW,eW=K.vers_carte(W); print("fond/poche : matiere sous la face cabine S, mini %.1f mm (profondeur sous S)"%(-eW.max()))
qX,eX=K.vers_carte(W,"X"); print("distance de la poche a la peau exterieure : %.1f .. %.1f mm ; a la face interieure de la glace (9.2) mini %.1f mm"%(np.abs(eX).min(),np.abs(eX).max(),(np.abs(eX)-9.2).min()))
fond=W[dep>dep.max()-1.5].mean(0); qf,ef=K.vers_carte(fond[None]); _,efx=K.vers_carte(fond[None],"X"); print("milieu du fond : %.1f mm derriere S, %.1f mm de la peau exterieure (glace int. a 9.2)"%(-ef[0],abs(efx[0])))
# distance poche -> face cabine vue (triangles de la nappe et du panneau a moins de 2mm de S)
allc=V[T].mean(1); _,ea_=K.vers_carte(allc); face=np.flatnonzero((np.abs(ea_)<1.5))
def sem(V,T,idx,n=10):
    w=np.array([(i,j,n-i-j) for i in range(n+1) for j in range(n+1-i)])/n
    return (V[T[idx]].transpose(0,2,1)@w.T).transpose(0,2,1).reshape(-1,3)
tree=cKDTree(sem(V,T,face,8)); print("poche -> face cabine (surface a moins de 1.5 mm de S) : mini %.1f mm"%(tree.query(W)[0].min()*MM))
# place le long du montant
vit=K.C("vitre_porte"); lr,_=vit.proche(qW); lc=vit.proche(q)[0][0]; print("milieu du creux, abscisse sur vitre_porte %.0f mm ; etendue %.0f..%.0f"%(lc,lr.min(),lr.max()))
l=vit.stations(10); Pc=vit.p(l); 
# cote oblique rectiligne
d2=np.gradient(Pc,l,axis=0); tg=unit(d2); i0=np.argmin(abs(l-lc)); ok=np.degrees(np.arccos(np.clip(tg@tg[i0],-1,1)))<12
# intervalle contigu
j=i0
while j>0 and ok[j-1]: j-=1
k=i0
while k<len(l)-1 and ok[k+1]: k+=1
print("bord oblique droit (a 12 deg) : %.0f..%.0f mm ; coin haut vers %.0f ; milieu du creux a %.0f %% depuis le haut"%(l[j],l[k],l[k],100*(l[k]-lc)/(l[k]-l[j])))
for y_ in (l[j],lc,l[k]): print("   p(l=%.0f)"%y_, vit.p([y_])[0].round(2))
