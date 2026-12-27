import sys, os, numpy as np
RC="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/creux/"; src=open(RC+"atelier_c.py",encoding="utf8").read(); i=src.index("for o in list(bpy.data.objects)"); exec(compile(src[:i],"a","exec"))
import geo, pieces_fus_escalier as E
print("line module",E.__file__); E.L.clear(); E.marchepied(); out={}
for d in E.L:
    p=d["p"]; o=geo.objet(p,d["nom"]) if hasattr(p,"f") else p; me=o.data; me.calc_loop_triangles(); V=np.array([v.co[:] for v in me.vertices]); out[d["nom"]+"|V0"]=V; T=np.array([t.vertices[:] for t in me.loop_triangles]); out[d["nom"]+"|T"]=T; W=(V/.0254)@geo.VERS_BLENDER[:3,:3]; out[d["nom"]+"|V"]=W; print("line",d["nom"],d.get("os_"),len(T),W.min(0).round(2),W.max(0).round(2))
np.savez(RC+"mp.npz",**out)
