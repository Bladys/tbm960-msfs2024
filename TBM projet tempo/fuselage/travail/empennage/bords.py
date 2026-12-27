# bords.py : ou sont les aretes ouvertes ou multiples (blender --background --python bords.py -- fichier.blend [NOM])
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente
import bpy,bmesh
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for o in bpy.data.objects:
    if o.type!="MESH" or (len(A)>1 and not o.name.startswith(tuple(A[1].split(",")))): continue
    b=bmesh.new(); b.from_mesh(o.data); h=lambda v:(round(v.co.x/.0254,3),round(v.co.z/.0254,3),round(-v.co.y/.0254,3))
    e1=[e for e in b.edges if len(e.link_faces)==1]; e3=[e for e in b.edges if len(e.link_faces)>2]
    if o.get("ouvert"): e1=[]
    for n,E in (("ouverte",e1),("multiple",e3)):
        for e in E[:14]: print(o.name,n,[h(v) for v in e.verts])
