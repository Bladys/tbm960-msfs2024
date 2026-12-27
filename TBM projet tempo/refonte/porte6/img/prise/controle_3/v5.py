exec(open("ras.py").read())
S=scene()
c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
q,_=K.vers_carte(c[None]); nin=K.normale(q,K._CX)[0]
tiles=[]
for sgn in (1,-1):
    t=c+ea*sgn*44/25.4
    e=t+unit(n*.85+nin*.25-ea*sgn*.45)*5
    tiles.append(rend(S,e,t,haut=ea,f=4.2,taille=(600,600),soleil=unit(n*.6+nin*.2+np.cross(ea,n)*.6),etiq=ETIQ))
    tiles.append(rend(S,e,t,haut=ea,f=4.2,taille=(600,600),soleil=unit(n*.3+ea*.7*sgn+np.cross(ea,n)*.4),mode="rasant",etiq=ETIQ))
im=Image.new("RGB",(1210,1210),"red")
for i,x in enumerate(tiles): im.paste(x,((i%2)*610,(i//2)*610))
im.save("v_bouts_creux.jpg",quality=93)
