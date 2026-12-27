exec(open("ras.py").read()); exec(open("com.py").read())
c=np.load("axes.npy")[0]
def split(S):
    out=[]
    for o in S:
        if o["nom"]=="PP_GARNITURE_HAUT":
            m=np.zeros(len(o["t"]),bool); m[ic]=True
            out.append(dict(o,t=o["t"][~m],n=o["n"][~m],col=o["col"][~m])); out.append(dict(o,nom="CREUX",t=o["t"][m],n=o["n"][m],col=o["col"][m]))
        else: out.append(o)
    return out
q,_=K.vers_carte(c[None]); nin=K.normale(q,K._CX)[0]
def vu(nom,e,ouv=0.0):
    S=split(scene(ouv)); cib=K.ouvre(c[None],ouv)[0] if ouv else c
    k=[i for i,o in enumerate(S) if o["nom"]=="CREUX"][0]
    _,i1,_=rend(S,e,cib,f=4.0,taille=(900,900),ids=True,ss=1,etiq=ETIQ); _,i2,_=rend([S[k]],e,cib,f=4.0,taille=(900,900),ids=True,ss=1)
    print("%-34s creux vu : %5.1f %% de son aire projetee (%d px)"%(nom,100*(i1==k).sum()/max((i2>=0).sum(),1),(i1==k).sum()))
for nom,d in (("oeil pilote",(0,0,0)),("8 cm a gauche",(.08,0,0)),("15 cm a gauche",(.15,0,0)),("15 cm en arriere",(0,0,-.15)),("10 cm en avant",(0,0,.1)),("10 cm plus bas",(0,-.1,0)),("10 cm gauche + 15 arriere",(.1,0,-.15))):
    vu(nom,OEIL+np.array(d)/.0254)
vu("copilote",OEIL*np.array((-1,1,1)))
vu("cabine, 2e rang gauche",OEIL+np.array((0,0,-1.1))/.0254)
vu("dehors avant-gauche (comme photo)",c+unit(np.array((.85,-.35,0)))*20)
vu("dehors gauche, a hauteur",c+unit(np.array((.95,0,-.1)))*40)
vu("dehors gauche, debout au sol",c+unit(np.array((.8,-.5,.3)))*45)
vu("dehors gauche arriere",c+unit(np.array((.75,-.2,-.6)))*40)
A=np.array(K.AXES["PORTE_PILOTE"][0]); ni=K.ouvre(np.array([[-1.,0,0]])+A,1.0)[0]-A; cr=K.ouvre(c[None],1.0)[0]
vu("porte 100 %, vue photo",cr+unit(ni+np.array((0,.05,-.35)))*30,1.0)
vu("porte 100 %, d'en dessous",cr+unit(ni+np.array((0,-.6,-.35)))*30,1.0)
