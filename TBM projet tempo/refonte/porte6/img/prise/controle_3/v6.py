exec(open("ras.py").read())
S=scene(); c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
q,_=K.vers_carte(c[None]); nin=K.normale(q,K._CX)[0]
e2=c+unit(n*.95-ea*.35)*12
im=Image.new("RGB",(1530,760),"red")
for k,(sgn) in enumerate((1,-1)):
    t=c+ea*sgn*42/25.4
    im.paste(rend(S,e2,t,haut=ea,f=6.0,taille=(500,760),soleil=unit(n*.5+ea*.7),etiq=ETIQ),(k*515,0))
    
t=c-ea*62/25.4
im.paste(rend(S,c+unit(n*.8+nin*.3-ea*.4)*9,t,haut=ea,f=2.4,taille=(500,760),mode="zebre",etiq=ETIQ),(1030,0))
im.save("v_zoom_creux.jpg",quality=93)
