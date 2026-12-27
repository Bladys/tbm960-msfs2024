# K dessine sur la photo d'origine : axe chrome, nervure, trous, cercle du phare, pour juger le calage local
from repere import *
im,x0,y0,e,b=capture("28"); a=Image.fromarray(np.clip(im,0,255).astype(np.uint8)); d=ImageDraw.Draw(a)
def L(P,c,w=1): q=(px(np.array(P,float))-[x0,y0])/e; d.line([tuple(z) for z in q],fill=c,width=w)
ax=K.AXE_CHROME; print(ax)
y,z=21.95,2.55; r=.49; o,_=rayon([(2000,2600)]); o=o  # contour apparent d'un cylindre parallele a X
c=np.array([y,z]); cam=o[1:3]; v=cam-c; D=np.linalg.norm(v); al=math.acos(r/D); base_=math.atan2(v[1],v[0])
for s in (1,-1):
    t_=base_+s*al; p=c+r*np.array([math.cos(t_),math.sin(t_)]); L([(-4.42,*p),(1.62,*p)],(255,0,255))
N=K.NERVURE_PHARE
for zz in (N["z"][1],): L([(N["x"][0],N["y"][0],zz),(N["x"][0],N["y"][1],zz),(N["x"][1],N["y"][1],zz),(N["x"][1],N["y"][0],zz),(N["x"][0],N["y"][0],zz)],(0,255,0))
for yy in N["trous_y"]: L([(-.55,yy,N["trous_z"]),(.65,yy,N["trous_z"])],(255,255,0))
A=np.radians(np.arange(0,361,5))
for R_ in (2.17,2.40): L(O+R_*np.cos(A)[:,None]*XL+R_*np.sin(A)[:,None]*YL,(0,200,255))
L(L2T(np.stack([2.39*np.cos(A),2.39*np.sin(A),0*A],1)),(255,120,0))
for yy in (24.0,19.4): L([(1.82*math.cos(t),yy,1.82*math.sin(t)) for t in np.radians(np.arange(0,181,6))],(255,0,0))
L([(2.28*math.cos(t),14.20,2.28*math.sin(t)) for t in np.radians(np.arange(0,181,6))],(255,0,0))
for s in (1,-1): L([(s*.315,13.95,2.95),(s*.315,15.25,2.95)],(0,255,0))
a.save(TR+"/travail/phare/ref/calage28.png")
