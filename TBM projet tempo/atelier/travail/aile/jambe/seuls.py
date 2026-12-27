import bpy, sys
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
o=bpy.data.objects[A[1]]; me=o.data; u={v for p in me.polygons for v in p.vertices}; W=o.matrix_world; L=[W@v.co for v in me.vertices if v.index not in u]
print(len(L),[(round(p.x/.0254,2),round(p.z/.0254,2),round(-p.y/.0254,2)) for p in L][:30]); e={x for ed in me.edges for x in ed.vertices}; print('aretes sans face', sum(1 for ed in me.edges if not any(True for _ in ())) and len([ed for ed in me.edges if ed.is_loose]))
