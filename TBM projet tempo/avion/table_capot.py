# table du bas du flanc gauche du capot reuni, pour la trappe de la prise de parc.   python table_capot.py <src nez> <mouv_fus_coffre.py>
import sys, re, ast
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree", "mathutils.kdtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, sys.argv[1]); import numpy as np, pieces_capot as C
from bombe_ventre import delta
X0 = np.array([8.0, -12.0]); PH = np.radians(5.0 - 2.5 * np.arange(37)); S = 61.5 + 1.5 * np.arange(8); R = np.zeros((8, 37))
for i, s in enumerate(S):
    P = np.array(C.section(float(s), 2400)); P = P[P[:, 0] >= -1e-6]; P[:, 1] += np.where(P[:, 1] < -6, delta(P[:, 0], s), 0); Q = P - X0; t = np.arctan2(Q[:, 1], Q[:, 0]); r = np.hypot(Q[:, 0], Q[:, 1]); m = (t < np.radians(20)) & (t > np.radians(-100)); k = np.argsort(t[m]); R[i] = np.interp(PH, t[m][k], r[m][k])
A = np.round(R * 1000).astype(int); p = sys.argv[2]; b = open(p, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n"); m = re.search(r"_R = np\.array\(\[\n(.*?)\]\) / 1000\.0", t, re.S); old = np.array(ast.literal_eval("[" + m.group(1) + "]")); D = A - old
print("ecart de la table (millieme de pouce), par station :"); [print("  s %.1f  min %+d max %+d ; angles ou > 20 : %s" % (S[i], D[i].min(), D[i].max(), [round(5 - 2.5 * j, 1) for j in np.where(np.abs(D[i]) > 20)[0]])) for i in range(8)]
if len(sys.argv) > 3 and sys.argv[3] == "ecrit":
    t = t[:m.start(1)] + ",\n".join("    [" + ", ".join(str(v) for v in l) + "]" for l in A) + t[m.end(1):]; ast.parse(t); open(p, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("table ecrite")
