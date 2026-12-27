# -*- coding: utf-8 -*-
"""vue2.py (Blender) : en un seul passage, depose la forme basse, relit les voisins, puis rend les vues demandees."""
import sys, time, traceback; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail")
_t0 = time.time()
def dit(*a): print("[%4d s]" % (time.time() - _t0), *a, flush=True)
if "sansdepot" not in sys.argv:
    for f in ("sauve_bas.py", "lit_voisins.py"):
        try: exec(compile(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/" + f, encoding="utf-8").read(), f, "exec"), {"__name__": "etape", "__file__": f}); dit(f, "fait")
        except Exception: traceback.print_exc(); dit(f, "RATE")
from monte import *
HAUTE = "haute" in sys.argv; vide(); d, I = charge()
if HAUTE: objets(d, I, "h", "HAUT", "__H", filtre=lambda n: not n["sym"]); objets(d, [dict(n) for n in I], "b", "BAS", filtre=lambda n: bool(n["sym"]))
else: objets(d, I, "b", "BAS")
dit('formes'); import grave
try: grave.pose_tout()
except Exception: traceback.print_exc()
dit('gravures'); MA.habille(); vitre_simple(); S = bpy.context.scene
RE.prepare("jour", ech=28, taille=(1600, 1000)); S.cycles.device = "CPU"; S.render.threads_mode = "FIXED"; S.render.threads = 4
a = bpy.data.lights.new("amb", "AREA"); a.size = 1.1; a.energy = 14; o = bpy.data.objects.new("amb", a); S.collection.objects.link(o); o.location = R.h_vers_blender((0, 24, -165)).tolist(); o.rotation_euler = (math.radians(75), 0, 0); o.visible_glossy = False
noms = [x for x in sys.argv if x.startswith("v_")] or ["v_ensemble", "v_jeu"]; pre = Z + "sortie/images/" + ([x[4:] for x in sys.argv if x.startswith("pre=")] or ["etape1_"])[0]
VUES = dict(v_ensemble=((-.35, 20.73, -151.86), (-.35, 14.9, -112), 92), v_porte=((-2, 17, -136), (24, 7, -127), 70), v_droite=((3, 17, -138), (-22, 1, -122), 72), v_haut=((2, 20, -152), (-3, 30.5, -122), 75), v_casq=((10, 26, -136), (3, 20, -112), 60), v_arriere=((0, 18, -116), (0, 12, -160), 90))
for n in noms:
    if n == "v_jeu": RE.jeu(pre + "jeu.png"); dit(n); continue
    e, v, c = VUES[n]; RE._camera(e, v, c, d_lum=.7); RE.fait(pre + n[2:] + ".png"); dit(n)
