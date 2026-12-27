# essai rapide du module, sans rendu : construit les pieces, compte les triangles, cherche les bords ouverts et les coques retournees
import sys, os, time
sys.dont_write_bytecode = True
CO = sys.argv[sys.argv.index("--") + 1]; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, bmesh, numpy as np
from geo import objet, IN
from finitions import F
F.update(FA.FINITIONS); import importlib
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
t0 = time.time(); P = importlib.import_module("pieces_gb23_chassis"); L = P.pieces(); tot = 0; noms = set()
for d in L:
    p = d["p"]; o = p if hasattr(p, "data") else objet(p, d["nom"], angle=getattr(p, "angle", 35.0)); me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); tot += n; q = []
    if d["nom"] in noms: q.append("NOM EN DOUBLE")
    noms.add(d["nom"]); inc = [m.name for m in me.materials if m.name not in F]
    if inc: q.append("finitions inconnues %s" % inc)
    b = bmesh.new(); b.from_mesh(me); ouv = sum(len(e.link_faces) == 1 for e in b.edges); mul = sum(len(e.link_faces) > 2 for e in b.edges); seuls = sum(not v.link_faces for v in b.verts); nul = sum(f.calc_area() < 1e-12 for f in b.faces)
    if ouv and not d.get("ouvert"): q.append("bord ouvert %d" % ouv)
    if mul: q.append("aretes multiples %d" % mul)
    if seuls: q.append("sommets seuls %d" % seuls)
    if nul: q.append("faces nulles %d" % nul)
    if d.get("ouvert") and not hasattr(p, "data"):      # SENS : normales de la construction contre celles que Blender retrouverait
        import copy
        r = copy.copy(p); r.sens = False; z = objet(r, "z", angle=35.0); u = np.array([tuple(f.normal) for f in me.polygons]); w = np.array([tuple(f.normal) for f in z.data.polygons]); k = int(((u * w).sum(1) < 0).sum()) if len(u) == len(w) else -1
        if k: q.append("sens different de Blender : %d faces sur %d" % (k, len(u)))
    b.free(); v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) * 1000; v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); lo, hi = v.min(0), v.max(0)
    print("%-30s %5d  x %6.1f %6.1f  h %6.1f %6.1f  a %7.1f %7.1f  %s" % (d["nom"], n, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], " ; ".join(q)))
print("TOTAL %d triangles, %d objets, %.1f s" % (tot, len(L), time.time() - t0))
