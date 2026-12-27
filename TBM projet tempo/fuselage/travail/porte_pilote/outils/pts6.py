import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
import pieces_fus_porte_pilote as Q
for n, px, s, d in (("voyant ar", (186, 190), 59.34, -3.02), ("vis haute", (135, 99), 60.97, -1.15), ("pene c", (147, 213), 57.6, -2.15), ("ferrure c", (108, 618), 44.8, -1.42), ("vis mi", (88, 530), 47.6, -1.15), ("anneau", (346, 1056), 26.74, -2.98), ("teton", (149, 764), 39.45, -1.38), ("vis doree", (201, 905), 34.2, -1.12), ("vis basse", (411, 1113), 19.2, -1.15), ("gache", (352, 1093), 23.3, -1.2)):
    v = pique("980", px); M = Q.sur_porte(f_haut if s > 41 else f_bas, s, d); print(n, px, "photo", "-" if v is None else "%s s %.2f e %.2f d %.2f" % (v[0].round(2), *v[1:4]), "| pose", M[:3, 3].round(2), "px", p980(M[:3, 3][None])[0].round(0), "abscisse", abscisse([M[:3, 3]])[0].round(2))
for n, f, s, d in (("AR", f_haut, 57.6, -2.13), ("HAUT", f_haut, 78.2, -2.15), ("AV", f_haut, 91.9, -2.15), ("BAS", f_bas, 22.9, -2.0)):
    M = Q.sur_porte(f, s, d); p, m = M[:3, 3], M[:3, 2]; r = REL(p[None])[:, 0]; h = habit(np.array([s]))[0]; print(n, "p", p.round(3).tolist(), "chant n", m.round(3).tolist(), "e %.2f d %.2f" % (r[3], r[2]), "cadre e %.2f" % np.interp(-d, -h[:7, 1], h[:7, 0]))
