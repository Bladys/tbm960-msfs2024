import bpy
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/sortie/"
bpy.ops.wm.open_mainfile(filepath=T+"mecanisme_essai.blend"); d={}
for o in bpy.data.objects:
    if o.type=="MESH": o.data.calc_loop_triangles(); print(o.name,len(o.data.loop_triangles),{k:o[k] for k in o.keys() if k in("groupe","os","os_")})
