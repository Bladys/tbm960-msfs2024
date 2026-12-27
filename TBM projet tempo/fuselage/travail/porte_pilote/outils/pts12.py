import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
import pieces_fus_porte_pilote as Q
def d2(n, px, cam="980"):
    v = pique(cam, px)
    if v is None: print(n, px, "-"); return
    r = REL(v[0][None])[:, 0]; print("%-16s %s H %s s %.2f e %.2f d %.2f w %.2f [%s] n %s" % (n, px, v[0].round(2), v[1], v[2], v[3], r[4], v[4], v[5].round(2)))
for n, px in (("fente haut", (401, 300)), ("fente milieu", (416, 331)), ("fente bas", (431, 362)), ("bossage hg", (412, 290)), ("bossage hd", (463, 292)), ("bossage bg", (446, 377)), ("bossage bd", (487, 372)), ("arete hg", (412, 312)), ("ligne noire h", (398, 316)), ("ligne noire b", (424, 370))): d2(n, px)
for k in ("PP_PENE_HAUT", "PP_PENE_AV"):
    v = MV.PENES[k]; M = Q.rep_pene(k); print(k, "chant", v[0], p980(np.array(v[0])[None]).round(0), "fond de fente", (M[:3, 3] - Q.FENTES[k][2] * M[:3, 2]).round(2), p980((M[:3, 3] - Q.FENTES[k][2] * M[:3, 2])[None]).round(0), "bouts", [p980((M[:3, 3] - 1.2 * M[:3, 2] + e * M[:3, 0])[None]).round(0).tolist() for e in (-1, 1)])
