exec(open("ras.py").read())
S=scene()
c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
q,_=K.vers_carte(c[None]); nin=K.normale(q,K._CX)[0]; nout=-nin
# 3. dessous, comme 930_porte_4 : vers le haut, glace a gauche, haut de l'image = haut du montant
d=unit(n*.8+nin*.45-ea*.75)
e=c+d*11
rend(S,e,c+ea*2.0/1,haut=ea,f=1.35,taille=(640,1100),soleil=unit(n*.3+ea*.5-np.cross(ea,n)*.7),etiq=ETIQ).save("v_dessous.jpg",quality=92)
e2=c+unit(n*.95-ea*.35)*12
rend(S,e2,c+ea*1.6,haut=ea,f=1.55,taille=(640,1100),soleil=unit(n*.5+ea*.7),etiq=ETIQ).save("v_dessous2.jpg",quality=92)
# 4. porte ouverte a 100 %, comme la photo
A=np.array(K.AXES["PORTE_PILOTE"][0]); cr=K.ouvre(c[None],1.0)[0]; ni=K.ouvre(np.array([[-1.,0,0]])+A,1.0)[0]-A
print("creux porte ouverte",cr.round(1),"face interieure regarde",ni.round(2))
S1=scene(1.0)
e=cr+unit(ni*1.0+np.array((0,.05,-.35)))*30
rend(S1,e,cr+np.array((0,-4.,0)),f=1.25,taille=(1100,900),soleil=unit(ni+np.array((0,1.0,0))),etiq=ETIQ).save("v_ouverte.jpg",quality=92); print(e.round(1))
