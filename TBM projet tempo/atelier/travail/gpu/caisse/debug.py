import sys
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy, bmesh, numpy as np
import pieces_gpu_caisse as P
def ouvo(o):
    b=bmesh.new(); b.from_mesh(o.data); r=[tuple(round(c/.0254,2) for c in e.verts[0].co) for e in b.edges if len(e.link_faces)==1]; return r
for d in (-35,-34,-30,-26):
    q=P.decalee(P.DOS0,d,(4,)); print(d,[tuple(round(x,1) for x in a) for a in q]); o=P.dalle(P.CG,P.contour(q),-.66,-.53,.03,P.TOLE); print("  ouvert",len(ouvo(o)),ouvo(o)[:4])
L=P.pieces(); v=[x for x in L if x["nom"]=="CAISSE_VIS"][0]; print("DOS0",[tuple(round(x,1) for x in a) for a in P.DOS0])
