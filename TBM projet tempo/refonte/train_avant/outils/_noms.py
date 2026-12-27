import sys, os, bpy
sys.dont_write_bytecode = True
J = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/avion/projet"
for f in ("TBM960_MOTEUR.blend", "TBM960_FUSELAGE.blend"):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(J, f)); D = {}
    for o in bpy.data.objects:
        if o.type == "MESH": o.data.calc_loop_triangles(); D.setdefault(str(o.get("os", "")), []).append((len(o.data.loop_triangles), o.name))
    for k, L in D.items(): print(f, "os", k, len(L), "objets", sum(t for t, _ in L), "tri :", " ".join(n for _, n in sorted(L, reverse=True))[:1500])
