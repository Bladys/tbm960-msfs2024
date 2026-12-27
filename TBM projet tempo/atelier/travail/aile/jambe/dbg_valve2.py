import sys
R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
sys.dont_write_bytecode=True; sys.path[:0]=[R+'commun',R+'aile']
import numpy as np, bpy, bmesh, geo, formes
from geo import *
from formes import *
import pieces_aile_jambe as J
def essai(nom,p,**k):
    q=propre(p); me=en_maillage(q,'t',**k); b=bmesh.new(); b.from_mesh(me); D=[tuple(np.round(np.array(v.co)/.0254,3)) for v in b.verts if not v.link_faces]; print(nom,k,'faces',len(q.f),'->',len(me.polygons),'sommets',len(q.v),'->',len(me.vertices),'seuls',len(D),D[:4])
h=six_pans(.27,.13,fin="visserie"); essai('six pans nu',h); essai('six pans nu sans souder',h,souder=0); essai('place',h.T(J.xv(2.14,-.18,2.42,J.UX))); essai('place sans recalcul',h.T(J.xv(2.14,-.18,2.42,J.UX)),recalcul=False); essai('raccord',raccord(.16,'inox')); essai('raccord place',raccord(.16,'inox').T(J.xv(1.50,J.YH,2.52,J.UZ)))
essai('chc',chc(.30,'visserie',14)); essai('bloc',bloc(J.rect(1.16,1.02,.09),0,1.24,.07,'alu_brosse'))
