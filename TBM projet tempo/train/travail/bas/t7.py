from face import *
import os; os.chdir(m.TR + "/travail/bas")
from subprocess import run
print("ydy4d3, X = 3.75, groupe COULISSANT : (Y, Z)")
for n, px, X in (("sommet coude", (552, 426), 2.6), ("bras avant y500", (505, 500), 3.75), ("bras avant y600", (478, 600), 3.75), ("bras avant y700", (451, 700), 3.75), ("bras avant y760", (433, 760), 3.75), ("bras arriere y500", (566, 500), 3.75), ("bras arriere y600", (541, 600), 3.75), ("bras arriere y700", (513, 700), 3.75), ("bras arriere y760", (498, 760), 3.75), ("moyeu avant", (396, 790), 4.95), ("moyeu arriere", (482, 790), 4.95), ("moyeu bas", (436, 842), 4.95), ("tete arriere haut", (622, 430), 0), ("tete arriere milieu", (616, 470), 0), ("tete arriere bas", (598, 500), 0), ("collier arriere haut", (653, 280), 0), ("collier arriere bas", (640, 335), 0)):
    q = m.plan("ydy4d3", px, 0, X, "COULISSANT" if "collier" not in n else "TOURNANT"); print("  %-22s" % n, q[1:])
print("lksn93")
for n, px, X, g in (("tete arriere haut", (400, 620), 0, "COULISSANT"), ("boulon arriere", (403, 655), 0, "COULISSANT"), ("tete arriere bas", (425, 697), 0, "COULISSANT"), ("tete bas avant", (505, 668), 0, "COULISSANT"), ("tete dessus au tube", (482, 597), 0, "COULISSANT"), ("tete dessus barillet", (540, 594), 0, "COULISSANT"), ("chrome av", (470, 540), 0, "COULISSANT"), ("chrome ar", (399, 540), 0, "COULISSANT"), ("collier ar haut", (346, 450), 0, "TOURNANT"), ("collier ar bas", (366, 500), 0, "TOURNANT"), ("collier av bas", (455, 487), 0, "TOURNANT"), ("dome index", (531, 412), 0, "TOURNANT"), ("index haut av", (510, 366), -.3, "TOURNANT"), ("index bas av", (516, 395), -.3, "TOURNANT")):
    q = m.plan("lksn93", px, 0, X, g); print("  %-22s" % n, q[1:])
