L = [('''G["toles"](); cam = G["cam"]''', '''for im in bpy.data.images:                                                       # images de l'avion assemble : reprises dans projet/texture quand leur ancien dossier n'existe plus
    if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath)):
        t = os.path.join(J, "texture", os.path.basename(im.filepath.replace("\\\\", "/")))
        if os.path.exists(t): im.filepath = t; im.reload()
LAMPES = [o for o in SC.objects if o.type == "LIGHT" and o.name.startswith("APPOINT")]
G["toles"](); cam = G["cam"]'''),
('''sys.argv = ["regarde.py", "--"] + arg;''', '''arg.append("lampes=0,30,-135,10;0,31,-185,14;0,31,-240,14"); sys.argv = ["regarde.py", "--"] + arg;'''),
('''    for o in SC.objects:                                                            # sans''', '''    for o in LAMPES: o.hide_render = not v.get("dedans")
    for o in SC.objects:                                                            # sans''')]
