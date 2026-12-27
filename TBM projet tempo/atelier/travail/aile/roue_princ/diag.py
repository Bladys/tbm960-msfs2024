# aretes ouvertes ou a plus de deux faces, dans le repere de la jante (r, angle, z) ; triangles par objet
import sys, math
sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun')
import chemin, file_attente
import bpy, bmesh, numpy as np
import geo, pieces_aile_roue_princ as R
from collections import Counter
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+1]); IN=.0254
inv=np.linalg.inv(R.JANTE); T=0
for o in sorted((o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('ROUEP')), key=lambda o:-sum(len(p.vertices)-2 for p in o.data.polygons)):
    n=sum(len(p.vertices)-2 for p in o.data.polygons); T+=n; bm=bmesh.new(); bm.from_mesh(o.data); L=[]
    for e in bm.edges:
        if len(e.link_faces)!=2:
            q=[]
            for v in e.verts:
                x,y,z=v.co; h=np.array([x/IN,z/IN,-y/IN,1]); l=inv@h; q.append('r%.3f a%.2f z%.3f'%(math.hypot(l[0],l[1]),math.degrees(math.atan2(l[1],l[0])),l[2]))
            L.append((len(e.link_faces),*q))
    print('%6d %-24s %s'%(n,o.name,'' if not L else 'aretes %d'%len(L)))
    if L and o.get('ouvert') is None:
        for l in L[:14]: print('        ',*l)
    bm.free()
print('total',T)
