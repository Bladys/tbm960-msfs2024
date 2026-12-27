# aretes visibles de pieces, projetees comme les vues Parker (u = X, v = Y - 1,4142 Z), dans le repere d'un dessin ; lignes.py -- blend nom=PIECE,PIECE;repere=JANTE|FREIN;sortie
import sys, math
sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun')
import chemin, file_attente
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import pieces_aile_roue_princ as R
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def rotz(d): c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1.]])
REP={'JANTE':np.linalg.inv(np.array(R.JANTE)),'FREIN':rotz(44.5)@np.linalg.inv(np.array(R.FREIN)),'ROUE':np.linalg.inv(np.array(R.ROUE))}
D=np.array([0,math.sqrt(2/3),math.sqrt(1/3)])
for job in A[1:]:
    noms,rep,sortie=job.split(';'); V,F=[],[]; bm0=[]
    for n in noms.split(','):
        o=bpy.data.objects[n]; co=np.zeros(3*len(o.data.vertices)); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)/IN; H=np.c_[co[:,0],co[:,2],-co[:,1],np.ones(len(co))]@REP[rep].T; k=len(V); V+=H[:,:3].tolist(); F+=[tuple(i+k for i in p.vertices) for p in o.data.polygons]
    V=np.array(V); bm=bmesh.new(); vs=[bm.verts.new(v) for v in V]
    for f in F:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    bm.normal_update(); T=BVHTree.FromBMesh(bm); P=[]; d=Vector(D)
    for e in bm.edges:
        L=e.link_faces
        if len(L)==2:
            a,b=L[0].normal,L[1].normal; sil=(a.dot(d)>0)!=(b.dot(d)>0); vif=a.angle(b,0)>math.radians(24)
            if not (sil or vif): continue
        p,q=e.verts[0].co,e.verts[1].co; n=max(1,int(((p-q).length)/.03)); 
        nn=sum((f.normal for f in L),Vector()); nn=nn.normalized() if nn.length>1e-6 else d
        for i in range(n+1):
            x=p+(q-p)*(i/n); x0=x+nn*.004+d*.006
            if T.ray_cast(x0,d,30)[0] is None: P.append((x.x,x.y-math.sqrt(2)*x.z,x.x,x.y,x.z))
    bm.free(); np.save(sortie,np.array(P)); print(noms,len(P),sortie)
