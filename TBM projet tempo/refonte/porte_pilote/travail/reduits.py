# garde les maillages reduits des garnitures (avant le depliage) dans un .blend, pour essayer les depliages sans tout refaire
import sys, os
sys.dont_write_bytecode = True
SF, sortie = sys.argv[sys.argv.index("--") + 1:][:2]; os.environ.setdefault("PP_CACHE", "1")
for p in (os.path.dirname(SF), SF): sys.path.insert(0, p)
import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import pieces_fus_porte_pilote as M
M.deplie_ = lambda o, *a, **k: 0
M.garnitures(); bpy.ops.wm.save_as_mainfile(filepath=sortie, compress=True)
