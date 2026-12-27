import bpy, bmesh, sys
from collections import Counter
IN=.0254
for n in sys.argv[sys.argv.index("--")+1:]:
    o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-7); L=[e for e in bm.edges if len(e.link_faces)!=2]; print(n,len(L),Counter(len(e.link_faces) for e in L)); [print("   ",len(e.link_faces),*["%.3f/%.3f/%.3f"%(v.co.x/IN,v.co.z/IN,-v.co.y/IN) for v in e.verts]) for e in L[:14]]
