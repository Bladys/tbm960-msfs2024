import sys, os, json, math
sys.dont_write_bytecode=True
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)), "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"]
import bpy, bmesh, numpy as np, time
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import tolerie as T, surface_fuselage as S
from geo import objet, somme, IN
J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../pointage/contours_ajustes.json")))
g=T.Carte(90); C=T.direct(g.flanc(T.arrondi(J["pilote"]["sommets"],J["pilote"]["rayons"]))); V=T.direct(g.flanc(T.arrondi(J["vitre_pilote"]["sommets"],J["vitre_pilote"]["rayons"])))
t=time.time(); peau=T.tole("PORTE_PILOTE",g,T.decale(C,-.05),[V],d0=-.06); print("porte %.1f s"%(time.time()-t), len(peau.data.polygons))
ext=T.direct(np.array([(-30,-100),(28,-100),(28,-150),(-30,-150)],float)); t=time.time(); f=T.tole("PEAU",g,ext,[T.decale(C,.05)],d0=-.05); print("peau %.1f s"%(time.time()-t), len(f.data.polygons))
j=objet(T.moulure(g,V,[(0,-.02),(.0,.06),(-.12,.10),(-.30,.08),(-.42,0),(-.42,-.10),(-.1,-.1)],"joint_noir"),"JOINT"); v=T.vis_fraisee(.31); M=T.reperes(g,T.le_long(C,1.05,.45)); vis=objet(T.seme(v,M),"VIS"); print("vis",len(M),len(v.f))
from fonte import *
for o in (peau,f,j,vis):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-7); nb=sum(1 for e in bm.edges if len(e.link_faces)!=2); vol=bm.calc_volume(signed=True)/IN**3; me=o.data; me.calc_loop_triangles(); n=np.array([c.vector[:] for c in me.corner_normals]); pn=np.array([p.normal[:] for p in me.polygons]); li=np.concatenate([[p.index]*p.loop_total for p in me.polygons]); d=(n*pn[li]).sum(1); print("%-14s tri %6d bords %d volume %.3f in3 aire %.1f  normales coin/face min %.2f"%(o.name,len(me.loop_triangles),nb,vol,sum(p.area for p in me.polygons)/IN**2,d.min())); bm.free()
bpy.ops.wm.save_as_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/essai_tole.blend",compress=True)
