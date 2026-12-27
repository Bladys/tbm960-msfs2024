exec(open("ras.py").read()); exec(open("com.py").read())
S=scene(); c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
_,idb,Z=rend(S,OEIL,c,f=2.4,taille=(900,760),ids=True,ss=1,etiq=ETIQ)
fw=unit(c-OEIL); rt=unit(np.cross(fw,(0,1,0))); up=np.cross(rt,fw); F=2.4*900
vit=K.C("vitre_porte"); lc=vit.proche(K.vers_carte(c[None])[0])[0][0]
def pt(p):
    x,y=p; d=fw+rt*(x+.5-450)/F-up*(y+.5-380)/F; return OEIL+d*Z[y,x]
for p in ((550,526),(575,531),(600,528),(620,540),(575,510),(575,550)):
    k=idb[p[1],p[0]]; P=pt(p); q,e=K.vers_carte(P[None]); l,dd=vit.proche(q); print(p,S[k]["nom"] if k>=0 else None, "x %+.0f mm"%(l[0]-lc),"sous S %.1f mm"%-e[0],"dist courbe %.1f"%dd[0], P.round(3))
P0=pt((575,531)); 
# gros plan : normales livrees / normales du maillage / zebre
exec(open("nrm.py").read().replace('for nom,ix in (("creux",ic),("ebrasement+bossage",ie)):','for nom,ix in ():'))
S2=[dict(o,n=acc[lab[T]]) if o["nom"]=="PP_GARNITURE_HAUT" else o for o in S]
im=Image.new("RGB",(1530,500),"red")
im.paste(rend(S,OEIL,P0,f=9,taille=(500,500),soleil=(-.3,.75,.55),etiq=ETIQ),(0,0))
im.paste(rend(S2,OEIL,P0,f=9,taille=(500,500),soleil=(-.3,.75,.55),etiq=ETIQ),(515,0))
im.paste(rend(S,OEIL,P0,f=9,taille=(500,500),mode="zebre",etiq=ETIQ),(1030,0))
im.save("v_pincement.jpg",quality=93)
# pente de la peau le long du montant : profil de saillie et courbure autour de ce point
X,prof=np.load("prof.npy")
for x in range(-104,-35,4): print("x %d saillie %.2f"%(x,np.interp(x,X,prof)),end="; ")
