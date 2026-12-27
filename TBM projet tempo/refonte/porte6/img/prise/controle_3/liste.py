import bpy, sys
bpy.ops.wm.open_mainfile(filepath="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_3/gele.blend")
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.type=='MESH':
        me=o.data; me.calc_loop_triangles()
        co=[o.matrix_world@v.co for v in me.vertices]
        mn=[min(c[i] for c in co) for i in range(3)]; mx=[max(c[i] for c in co) for i in range(3)]
        print(o.name, o.get('groupe'), len(me.vertices), len(me.loop_triangles), [m.name for m in me.materials], [round(v,3) for v in mn], [round(v,3) for v in mx], o.parent.name if o.parent else '')
    else:
        print(o.name, o.type, o.parent.name if o.parent else '')
print("actions", [a.name for a in bpy.data.actions])
