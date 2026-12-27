"""essai de pose d'un autocollant (meme grille que atlas.pose_decor) : hauteur mini au-dessus de la coque selon la profondeur du centre et l'inclinaison du plan de projection"""
import sys; sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0]=[W+"/commun",W+"/aile"]
import chemin, famille as FA, bpy, numpy as np, math, cotes_aile as G, pieces_aile_mecavolet as M
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; K=1/25.4
def H(o): B=np.array(o.matrix_world); c=np.array([v.co for v in o.data.vertices])@B[:3,:3].T+B[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
o=bpy.data.objects["MVOLET_CARENAGE_FIXE_C"]; T=BVHTree.FromPolygons([tuple(q) for q in H(o).tolist()],[tuple(p.vertices) for p in o.data.polygons]); R=M.MR["C"]; P=M.coque("C","fixe"); N=M._normales(P)
def essai(s,prof,incl,l,h):
    X,Y=M._surface(P,N,s,prof,1); u=np.array([0,1.,0]); u=u-(u@Y)*Y; u/=np.linalg.norm(u); a=math.radians(incl); n=Y*math.cos(a)-u*math.sin(a); O=(R@np.r_[X*K,1])[:3]; n=R[:3,:3]@n; n/=np.linalg.norm(n); up=R[:3,:3]@np.array([0,1.,0]); up=up-(up@n)*n; up/=np.linalg.norm(up); x=np.cross(up,n); l,h=l*K,h*K; pas=max(.28,max(l,h)/60); nx,ny=max(2,round(l/pas)),max(2,round(h/pas)); e=.006
    f=lambda a,b: (lambda q: None if q[0] is None else 2.5-q[3])(T.ray_cast(Vector(O+x*a+up*b+2.5*n),Vector(-n),6.0)); xs=[(i/nx-.5)*(l-e) for i in range(nx+1)]; ys=[(j/ny-.5)*(h-e) for j in range(ny+1)]; Z=np.array([[f(a,b) if f(a,b) is not None else np.nan for a in xs] for b in ys])+.010; mn=9; ou=None
    for j in range(ny):
        for i in range(nx):
            for v in np.linspace(0,1,7):
                for w in np.linspace(0,1,7):
                    a=xs[i]+(xs[i+1]-xs[i])*v; b=ys[j]+(ys[j+1]-ys[j])*w; z=(Z[j,i]+(Z[j,i+1]-Z[j,i])*v+(Z[j+1,i+1]-Z[j,i+1])*w) if w<=v else (Z[j,i]+(Z[j+1,i+1]-Z[j+1,i])*v+(Z[j+1,i]-Z[j,i])*w); q=f(a,b)
                    if q is not None and z-q<mn: mn=z-q; ou=(round(a/K,1),round(b/K,1))
    c=[f(0,b) for b in ys]; long=sum(math.hypot(ys[j+1]-ys[j],c[j+1]-c[j]) for j in range(ny))/K; return mn/K,ou,long,Z[0].max()/K-Z[-1].max()/K
for prof in (40,38,36):
    for incl in (0,10,15,20,25,30): r=essai(-172.0,prof,incl,63,66 if incl==0 else 62); print("ESSAI prof",prof,"incl",incl,"hauteur mini %.2f mm en %s, longueur vraie %.1f mm"%(r[0],r[1],r[2]))
