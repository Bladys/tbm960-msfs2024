import bpy
bpy.ops.wm.open_mainfile(filepath="img/b2.blend")
o=bpy.data.objects["PC_GARNI_COUSSIN_COUTURE"]; print("couture normale moyenne x",np.mean([p.normal.x for p in o.data.polygons]))
VI=__import__("pieces_fus_vitrage"); k,C=VI.bord_interieur("F3"); print(len(C))
for a,b in ((4,6),(7,7),(10,8),(14,8),(20,8)): print(a,b,len(P.T.serre(C,a,b)))
