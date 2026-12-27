exec(open("ras.py").read())
S1=scene(1.0); S=scene()
c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
cr=K.ouvre(c[None],1.0)[0]; A=np.array(K.AXES["PORTE_PILOTE"][0]); ni=K.ouvre(np.array([[-1.,0,0]])+A,1.0)[0]-A
e=cr+unit(ni*1.0+np.array((0,.05,-.35)))*30
a=rend(S1,e,cr,f=4.2,taille=(900,560),soleil=unit(ni+np.array((0,1.0,0))),etiq=ETIQ)
b=rend(S1,e,cr,f=4.2,taille=(900,560),soleil=unit(np.array((0,-.3,0))+ea*.95+ni*.2),mode="rasant",etiq=ETIQ)
im=Image.new("RGB",(1810,560),"red"); im.paste(a,(0,0)); im.paste(b,(910,0)); im.save("v_ouverte_zoom.jpg",quality=93)
q,_=K.vers_carte(c[None]); nin=K.normale(q,K._CX)[0]
e2=c+unit(n*.8+nin*.3-ea*.1)*14
a=rend(S,e2,c,haut=ea,f=2.6,taille=(600,1100),soleil=unit(n*.25+ea*.95+nin*.1),mode="rasant",etiq=ETIQ)
b=rend(S,e2,c,haut=ea,f=2.6,taille=(600,1100),soleil=unit(n*.25-ea*.95+nin*.1),mode="rasant",etiq=ETIQ)
z=rend(S,e2,c,haut=ea,f=2.6,taille=(600,1100),mode="zebre",etiq=ETIQ)
im=Image.new("RGB",(1820,1100),"red"); im.paste(a,(0,0)); im.paste(b,(610,0)); im.paste(z,(1220,0)); im.save("v_rasant.jpg",quality=93)
