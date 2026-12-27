# -*- coding: utf-8 -*-
"""baie des feux d'un fichier maitre (ens1.blend), comme en jeu, glace cachee : bl dos_baie.py -- <blend> <prefixe d'image>"""
import os, sys
A = sys.argv[sys.argv.index("--") + 1:]; ICI = os.path.dirname(os.path.abspath(__file__)); s = open(ICI + "/dos_t5.py", encoding="utf-8").read(); exec(compile(s[:s.index("for col in (")], "dos", "exec"), globals())
bpy.ops.wm.open_mainfile(filepath=A[0]); SC, M, cam = preparer(lambda o: "os" in o and o.get("cote", "") != "d" and not o.name.startswith("SAUMON_GLACE"))
for n, c, d, l in (("dessous", (240, 3, -137), (.1, -1, -.1), 13), ("dessous_av", (240, 3, -137), (.2, -1, .6), 13), ("dessus_av", (240, 4, -137), (.1, 1, .8), 13), ("face", (240, 4, -138), (.3, .1, 1), 13), ("cote_e", (241, 4, -139), (1, -.3, .8), 13), ("cote_i", (239, 4, -137), (-.6, -.5, 1), 13)): vue(SC, cam, A[1] + "_" + n, c, d, l)
