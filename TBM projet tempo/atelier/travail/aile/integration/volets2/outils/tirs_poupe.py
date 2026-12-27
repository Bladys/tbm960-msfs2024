"""tirs depuis l'arriere sur les trois carenages mobiles : grille de 9 x 9 rayons par poupe, dans la direction +a (du bord de fuite vers l'avant), et 9 x 9 obliques a +-20 degres ; compte ceux qui entrent dans le creux de la coque (premiere face touchee = face interieure) ou qui traversent la coque sans la toucher par devant"""
import bpy, sys, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import cotes_aile as G, mouv_aile_mecavolet as V
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); IN=.0254; dg=bpy.context.evaluated_depsgraph_get(); tot=0
for k in "ICE":
    o=next(q for q in bpy.data.objects if q.type=="MESH" and q.name.startswith("MVOLET_CARENAGE_MOBILE_"+k) and not q.name.endswith("_D")); m=o.evaluated_get(dg).to_mesh(); W=o.matrix_world; co=[W@v.co for v in m.vertices]; H=np.array([[v.x/IN,v.z/IN,-v.y/IN] for v in co]); T=BVHTree.FromPolygons([tuple(q) for q in H.tolist()],[tuple(p.vertices) for p in m.polygons]); fin=[m.materials[p.material_index].name if m.materials else "" for p in m.polygons]
    P=V.coque(k,"mobile"); R=G.RAILS[k]; n=0; tr=0; de=0; touche=0; L=[]
    for i in range(len(P)-4,0,-1): pass
    st=P[-4]; s0=float(st[:,0].max())+60
    for ix in range(9):
        for iy in range(9):
            b=.04+.92*iy/8; j=np.arange(len(st)); hb=np.interp(b,np.linspace(0,1,17),np.linspace(st[0,1],st[16,1],17)); lo=np.interp(-hb,-st[:17,1],st[:17,2]); hi=np.interp(-hb,-st[:15:-1,1],st[:15:-1,2]); t=lo+(hi-lo)*(.05+.9*ix/8)
            for az in (0,-20,20):
                o_=np.array(R.pt(s0,hb,t),float); d=np.array([math.sin(math.radians(az)),0,math.cos(math.radians(az))]); o_=o_-d*0; c=np.array(R.pt(float(np.interp(b,[0,1],[P[-1,0,0],P[-1,16,0]]))-3,hb,t),float); o_=c-d*3.0
                q=T.ray_cast(Vector(o_),Vector(d),40.0); n+=1
                if q[0] is None: tr+=1; continue
                touche+=1
                if q[1].dot(Vector(d))>0: de+=1; L.append((k,az,ix,iy))
    print("CARENAGE",k,":",n,"tirs, touches",touche,", traversants",tr,", dos",de,L[:4]); tot+=de
