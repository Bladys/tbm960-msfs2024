# -*- coding: utf-8 -*-
from modif1 import rempl
rempl("pieces_fus_coffre.py",[
("""p += tole_plate(KC, T.direct(np.array(rect(2.25, 1.30, .04, -1.20, -69.40, 45))), (), -.105, -.055, (.9, 2.3), "ruban_brun", "ruban_brun", "ruban_brun")""",
"""p += tole_plate(KC, T.direct(np.array(rect(2.66, .80, .04, -1.87, -69.43, 45))), (), -.105, -.055, (.9, 2.3), "ruban_brun", "ruban_brun", "ruban_brun")"""),
("""    q = g(-.50, -69.40); pose("gpu_trappe_lignes",""","""    q = g(-.82, -69.43); pose("gpu_trappe_lignes","""),
])
rempl("dessins_fus_coffre.py",[
("gpu_trappe_lignes=(1.10, .42)","gpu_trappe_lignes=(.72, .42)"),
("""t = Toile("gpu_trappe_lignes"); t.mots(-.53, .53, .105, 2, .21, .085, (206, 204, 196, 255), 4)""","""t = Toile("gpu_trappe_lignes"); t.mots(-.34, .34, .105, 2, .21, .085, (206, 204, 196, 255), 4)"""),
])
