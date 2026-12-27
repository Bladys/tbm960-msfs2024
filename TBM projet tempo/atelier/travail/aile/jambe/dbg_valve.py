import sys, os
R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
sys.dont_write_bytecode=True; sys.path[:0]=[R+'commun',R+'aile']
import numpy as np, bpy, bmesh, geo, formes
import pieces_aile_jambe as J
p=J.p_verin_valve(); q=formes.propre(p); print('sommets',len(p.v),len(q.v),'faces',len(p.f),len(q.f)); print('propre du module est', J.propre.__module__, J.propre.__doc__)
me=geo.en_maillage(q,'t'); b=bmesh.new(); b.from_mesh(me); print('seuls',sum(1 for v in b.verts if not v.link_faces),'aretes seules',sum(1 for e in b.edges if not e.link_faces))
