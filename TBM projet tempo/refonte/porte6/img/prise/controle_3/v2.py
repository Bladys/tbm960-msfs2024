exec(open("ras.py").read())
S=scene(); et=R["PP_ETIQUETTE_PRISE"]["v"].mean(0)
a=rend(S,OEIL,et,f=7.0,taille=(560,420),soleil=(-.3,.75,.55),etiq=ETIQ)
# etiquette de face, haut de l'image = haut du montant
o=R["PP_ETIQUETTE_PRISE"]; P=o["v"]; tn=o["tn"].reshape(-1,3).mean(0); tn=unit(tn)
vit=K.C("vitre_porte"); l=vit.proche(K.vers_carte(et[None])[0])[0][0]; up=unit(vit.p([l+10])[0]-vit.p([l-10])[0]); 
if up[1]<0: up=-up
b=rend(S,et+tn*9,et,haut=up,f=2.2,taille=(560,420),soleil=tn+np.array((.3,.3,0)),etiq=ETIQ)
im=Image.new("RGB",(1130,420),"white"); im.paste(a,(0,0)); im.paste(b,(570,0)); im.save("v_etiq.jpg",quality=93)
# visibilite de l'etiquette selon la place de l'oeil
for nom,d in (("oeil",(0,0,0)),("8 cm a gauche",(.08,0,0)),("8 cm a droite",(-.08,0,0)),("10 cm en avant",(0,0,.1)),("10 cm en arriere",(0,0,-.1)),("8 cm plus haut",(0,.08,0)),("8 cm plus bas",(0,-.08,0))):
    e=OEIL+np.array(d)/.0254
    _,idb,_=rend(S,e,et,f=6,taille=(600,450),etiq=ETIQ,ids=True,ss=1)
    k=[i for i,o_ in enumerate(S) if o_["nom"]=="PP_ETIQUETTE_PRISE"][0]; nv=(idb==k).sum()
    _,idb2,_=rend([S[k]],e,et,f=6,taille=(600,450),etiq=ETIQ,ids=True,ss=1); tot=(idb2>=0).sum()
    ang=np.degrees(np.arccos(np.clip(tn@unit(e-et),-1,1)))
    print(f"{nom:18s} etiquette visible {100*nv/max(tot,1):.0f} % de sa surface projetee ; incidence {ang:.0f} deg ; pixels {nv}")
print("distance oeil-etiquette mm", np.linalg.norm(OEIL-et)*25.4)
