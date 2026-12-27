# bord de l'ouverture de la cloison pare-feu dans le fichier donne, compare a K.DECOUPE_CLOISON et a mon panneau
import bpy, bmesh, sys, numpy as np
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import cotes_train as K
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254
o=bpy.data.objects["CLOISON_PAREFEU"]; print("module",o.get("module"),"os",o.get("os")); me=o.data; B=np.array(o.matrix_world); c=np.array([v.co for v in me.vertices])@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
bm=bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table(); L=[]
for e in bm.edges:
    p,q=c[e.verts[0].index],c[e.verts[1].index]
    if max(abs(p[0]),abs(q[0]))<8 and max(p[1],q[1])<-7.5 and min(p[1],q[1])>-26.5 and (len(e.link_faces)!=2 or e.calc_face_angle(0)>1.0): L.append((p,q))
print("aretes vives",len(L)); S=set()
for p,q in L:
    for r in (p,q): S.add((round(float(r[0]),2),round(float(r[1]),2)))
print("coins",sorted(S,key=lambda r:(-r[0],-r[1])))
print("K",K.DECOUPE_CLOISON)
