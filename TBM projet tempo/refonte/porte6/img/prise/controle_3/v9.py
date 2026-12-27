exec(open("ras.py").read())
S=scene(); c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
_,idb,Z=rend(S,OEIL,c,f=2.4,taille=(900,760),ids=True,ss=1,etiq=ETIQ)
fw=unit(c-OEIL); rt=unit(np.cross(fw,(0,1,0))); up=np.cross(rt,fw); F=2.4*900
def pt(x,y): d=fw+rt*(x+.5-450)/F-up*(y+.5-380)/F; return OEIL+d*Z[y,x]
P0=pt(392,300)
vit=K.C("vitre_porte"); lc=vit.proche(K.vers_carte(c[None])[0])[0][0]; q,e=K.vers_carte(P0[None]); print("x",vit.proche(q)[0][0]-lc,"sous S",-e[0])
im=Image.new("RGB",(1015,500),"red")
im.paste(rend(S,OEIL,P0,f=8,taille=(500,500),soleil=(-.3,.75,.55),etiq=ETIQ),(0,0))
im.paste(rend(S,OEIL,P0,f=8,taille=(500,500),mode="zebre",etiq=ETIQ),(515,0))
im.save("v_bout_haut.jpg",quality=93)
