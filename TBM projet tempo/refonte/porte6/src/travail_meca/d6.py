import bpy,sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import numpy as np; bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/sortie/mecanisme_essai.blend"); import pieces6_mecanisme as Z
for n,N in(("PP_TRANCHE_SOMBRE",Z.TR_),("PP_CADRE",Z.BN),("PP_SEUIL",Z.CL),("PP_CORDON",Z.CL)):
    me=bpy.data.objects[n].data; me.calc_loop_triangles()
    for t in me.loop_triangles:
        P=np.array([me.vertices[i].co for i in t.vertices]); f=np.cross(P[1]-P[0],P[2]-P[0]); f/=np.linalg.norm(f); q=min(float(np.dot(f,me.corner_normals[l].vector)) for l in t.loops)
        if q<.05: c=P.mean(0); H=np.array([c[0],c[2],-c[1]])/.0254; print(n,H.round(2),"l,u",[round(v,1) for v in N.pied(H,0,Z.TOUR)],"cos %.2f"%q,"aire mm2 %.1f"%(np.linalg.norm(np.cross(P[1]-P[0],P[2]-P[0]))*5e5))
