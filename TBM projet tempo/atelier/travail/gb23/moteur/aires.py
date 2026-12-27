"""aire par pièce (pouces carrés) et part de l'aire orientée vers le bas ou l'intérieur ; densité de pixels attendue sur une planche de 4096"""
import sys, bpy, numpy as np, math
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L = []
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o: continue
    s = sum(p.area for p in o.data.polygons) / .0254 ** 2; L.append((s, o.name, o.get("densite", 1.0)))
T = sum(s * d * d for s, _, d in L); print("total %.0f pouces carres ; pixels par pouce a densite 1 : %.0f (remplissage 65 %%)" % (T, math.sqrt(.65 * 4096 ** 2 / T)))
for s, n, d in sorted(L, reverse=True): print("AIRE %7.1f %5.1f %%  %s  densite %.2f" % (s, 100 * s * d * d / T, n, d))
