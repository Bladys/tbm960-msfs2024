exec(open("ras.py").read()); exec(open("nrm.py").read().replace('for nom,ix in (("creux",ic),("ebrasement+bossage",ie)):','for nom,ix in ():'))
S=scene(); c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
def avec(N):
    return [dict(o,n=N) if o["nom"]=="PP_GARNITURE_HAUT" else o for o in S]
N2=TN.copy(); N2[ic]=acc[lab[T[ic]]]
# normales geometriques du creux seul (sans les faces de l'ebrasement au contour)
e2=c+unit(n*.95-ea*.35)*12
im=Image.new("RGB",(1415,620),"red")
def v(Sx,sgn): 
    t=c+ea*sgn*43/25.4; return rend(Sx,e2,t,haut=ea,f=9.0,taille=(350,620),soleil=unit(n*.5+ea*.7),etiq=ETIQ)
for k,(Sx,s) in enumerate(((S,1),(avec(N2),1),(S,-1),(avec(N2),-1))): im.paste(v(Sx,s),(k*355,0))
im.save("v_ergot.jpg",quality=94)
# positions des coins faux
d=np.degrees(np.arccos(np.clip((TN*acc[lab[T]]).sum(2),-1,1)))
bad=np.argwhere(d[ic]>12); Q=V[T[ic][bad[:,0],bad[:,1]]]
u=np.unique(np.round(np.c_[(Q-c)@ea*MM,(Q-c)@np.cross(n,ea)*MM,-(Q-c)@n*MM],1),axis=0); print("coins > 12 deg (long, travers, profondeur mm):",u.tolist())
