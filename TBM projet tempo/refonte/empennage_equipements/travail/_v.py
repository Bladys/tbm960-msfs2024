import sys, os, math, time, traceback; sys.dont_write_bytecode=True; ICI=os.path.dirname(os.path.abspath(__file__)); C=os.path.join(ICI,"..","src","fuselage"); sys.path[:0]=[os.path.join(ICI,"factice"),C]
import numpy as np, geo, atlas, mathutils, tolerie as TO; TO.Vector=mathutils.Vector; atlas.normales_ponderees=lambda *a,**k:None
src=open(os.path.join(ICI,"sans_blender.py"),encoding="utf-8").read(); exec(src[src.index("import numpy as np, bpy"):src.index("geo.objet = objet")]); geo.objet=objet
import pieces_fus_empennage as E; E.objet=objet
ad=E.arete_dorsale(); A=E.Sur(ad); y=np.array([32.9]); a=np.array([-274.0])
for c in (1,-1):
    p,n=A.flanc(y,a,c); print(c,p,n, A.dessous(p[0],n[0])); E._PEAU[0]=A; x=np.array([0,0,1.0]); x=x-(x@n[0])*n[0]; x/=np.linalg.norm(x); print(E.assoit(p[0],n[0],x,np.cross(n[0],x),.4)); print([A.dessous(p[0]+.29*(i*x+j*np.cross(n[0],x)),n[0]) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))])
Z=np.load(ICI+"/e5.npz"); k=[i for i,m in enumerate(Z["noms"]) if str(m).startswith("QUEUE_ARETE")][0]; P=Z["P"][Z["K"]==k].astype(float); B=E.Sur(E.Piece().ajoute(P.reshape(-1,3),[(3*i,3*i+1,3*i+2) for i in range(len(P))],[[(0,0)]*3]*len(P),"x")) if 1 else 0
for c in (1,-1): print("npz",c,B.flanc(y,a,c))
