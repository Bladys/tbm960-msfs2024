import sys, os, bpy, math, traceback
from mathutils import Matrix, Vector
SDK = r"C:\MSFS 2024 SDK\Tools\Blender"
for d in ("modules", "addons"): sys.path.insert(0, os.path.join(SDK, d))
bpy.ops.preferences.addon_enable(module="io_scene_gltf2_msfs_2024")
OUT = sys.argv[sys.argv.index("--")+1]
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def img(nom, coul):
    p = os.path.join(OUT, "texture", nom)
    i = bpy.data.images.new(nom, 64, 64, alpha=False); i.generated_color = coul
    i.filepath_raw = p; i.file_format = 'PNG'; i.save()
    i2 = bpy.data.images.load(p); return i2
alb, orm, nor = img("T_ALBD.png",(0.1,0.1,0.1,1)), img("T_COMP.png",(1,0.4,0,1)), img("T_NORM.png",(0.5,0.5,1,1))
mat = bpy.data.materials.new("PROP_MAT"); mat.use_nodes = True
mat.msfs_material_type = "msfs_propeller"
mat.msfs_base_color_texture = alb; mat.msfs_occlusion_metallic_roughness_texture = orm; mat.msfs_normal_texture = nor
for lod in (0, 1):
    col = bpy.data.collections.new(f"ESSAI_LOD{lod}"); sc.collection.children.link(col)
    ad = bpy.data.armatures.new(f"arm{lod}"); arm = bpy.data.objects.new(f"PROP_ARM_x{lod}", ad); col.objects.link(arm)
    arm.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    r = ad.edit_bones.new("racine"); r.head=(0,0,0); r.tail=(0,0,0.2)
    for k in range(5):
        a = math.radians(72*k); b = ad.edit_bones.new(f"pale_{k+1}"); b.head=(0,0,0); b.tail=(math.sin(a)*0.5, math.cos(a)*0.5, 0); b.parent = r
    bpy.ops.object.mode_set(mode='OBJECT')
    me = bpy.data.meshes.new("m"); vs=[]; fs=[]
    for k in range(5):
        a = math.radians(72*k); u=Vector((math.sin(a),math.cos(a),0)); w=Vector((math.cos(a),-math.sin(a),0)); n=len(vs)
        for (s,t) in ((0.1,-0.05),(0.1,0.05),(1,0.05),(1,-0.05)): vs.append(u*s+w*t)
        fs.append((n,n+1,n+2,n+3))
    me.from_pydata([tuple(v) for v in vs],[],fs); me.uv_layers.new(name="UVMap"); me.materials.append(mat)
    ob = bpy.data.objects.new(f"PROP_x{lod}", me); col.objects.link(ob); ob.parent = arm
    for k in range(5):
        g = ob.vertex_groups.new(name=f"pale_{k+1}"); g.add(list(range(4*k,4*k+4)),1.0,'REPLACE')
    md = ob.modifiers.new("Armature","ARMATURE"); md.object = arm
    act = bpy.data.actions.new("PROPELLER_PITCH")
    arm.animation_data_create()
    for f in (0, 180, 360):
        for k in range(5):
            pb = arm.pose.bones[f"pale_{k+1}"]; pb.rotation_mode='QUATERNION'
            pb.rotation_quaternion = Matrix.Rotation(math.radians(f),4,'Y').to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)
    a = arm.animation_data.action; a.name = f"PROPELLER_PITCH_{lod}"
    tr = arm.animation_data.nla_tracks.new(); tr.name = "PROPELLER_PITCH"; st = tr.strips.new("PROPELLER_PITCH", 0, a); arm.animation_data.action = None
sc.frame_start=0; sc.frame_end=360
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"essai.blend"))
from _addons_common import p4
p4.get_client_workspaces = lambda: []
from io_scene_gltf2_msfs_2024.io.com import msfs_logs
from io_scene_gltf2_msfs_2024.io.exp import lod_groups as LG, export_settings as ES
ES.init_setting_presets(sc)
print("SCENE PROPS", [p for p in dir(sc) if 'msfs' in p.lower() or 'multi' in p.lower()])
print("ES", [n for n in dir(ES) if not n.startswith('_')])
print('MODES', [i.identifier for i in sc.bl_rna.properties['msfs_export_mode'].enum_items], sc.msfs_export_mode); sc.msfs_export_mode='COLLECTIONS'
LG.reload_lod_groups(sc)
gr = LG.get_scene_lod_groups(sc)
for g in gr:
    print("GROUPE", g.name, [ (l.name, l.file_name, l.lod_value, l.collection, l.objectLOD) for l in g.lods], g.settings_preset, repr(g.folder_path))
    if g.name.upper().startswith("ESSAI"):
        g.enabled = True; g.folder_path = os.path.join(OUT,"model"); g.generate_xml = True
        for i,l in enumerate(g.lods): l.enabled = True; l.lod_value = (50,10)[i]
    else: g.enabled = False
try:
    print("EXPORT", bpy.ops.msfs2024.multi_export_gltf(export_mode='COLLECTIONS', called_in_subprocess=True))
except Exception: traceback.print_exc()

lg = msfs_logs.get_logger()
print("JOURNAL", [n for n in dir(lg) if not n.startswith("__")])
for nom in ("logs","_logs","errors","warnings"):
    v = getattr(lg, nom, None)
    if v is not None and not callable(v):
        for x in (v.values() if isinstance(v, dict) else v): print("LOG", nom, getattr(x,"__dict__",x))
