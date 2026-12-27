import bpy,sys
from mathutils import Vector
f=sys.argv[sys.argv.index("--")+1]
with bpy.data.libraries.load(f,link=False) as (s,d): d.objects=list(s.objects)
for o in d.objects:
    if o is None or o.type!="MESH": print("--",o and o.name); continue
    c=[o.matrix_world@v.co for v in o.data.vertices]; B=[(min(v[k] for v in c),max(v[k] for v in c)) for k in range(3)] if c else []
    H=[tuple(round(x/.0254,1) for x in b) for b in B]; print(o.name,len(o.data.polygons),[m.name for m in o.data.materials if m],"x",H[0],"a",(-H[1][1],-H[1][0]),"y",H[2],{k:(o[k] if isinstance(o[k],(str,int,float)) else "..") for k in o.keys()} if len(o.keys()) else "", o.parent.name if o.parent else "")
