# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
C = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/cales/"
remplace(C + "cotes_cales.py", [
 ('''PAS_NOEUD = .108 ''', '''PAS_NOEUD = .070 '''),
 ('''PAS_ANNEAU = dict(fine=.148, simple=PAS_CORDE / 8)''', '''PAS_ANNEAU = dict(fine=.106, simple=PAS_CORDE / 8)'''),
])
remplace(C + "pieces_cales_blocs.py", [
 ('''    if bout:                                                                         # bout fondu : legerement bombe, un secteur par toron
        c0 = len(V); V = np.vstack([V, Q[0] - T[0] * .055]); rond = lambda x: (9000.0 - r[x] * math.cos(a[x]), r[x] * math.sin(a[x]))
        for j in range(n): F.append([c0, (j + 1) % n, j]); UV.append([(9000.0, 0.0), rond(j + 1), rond(j)]); fin.append("corde_noire" if S[j][2] == 2 else "corde_jaune")
''', '''    if bout:                                                                         # bout coupe a chaud : bourrelet fondu, rond, un secteur par toron
        E = ((1.0, 0.0), (.90, .042), (.60, .078)); rond = lambda x, e: (9000.0 - e * r[x] * math.cos(a[x]), e * r[x] * math.sin(a[x])); L = [np.arange(n)]
        for e, h in E[1:]: L.append(len(V) + np.arange(n)); V = np.vstack([V, Q[0] + e * (V[:n] - Q[0]) * (1 + .06 * (e > .8)) - T[0] * h])
        c0 = len(V); V = np.vstack([V, Q[0] - T[0] * .090])
        for j in range(n):
            k = (j + 1) % n; c = "corde_noire" if S[j][2] == 2 else "corde_jaune"
            for i in range(len(E) - 1): p, q_ = E[i][0], E[i + 1][0]; F += [[L[i][k], L[i][j], L[i + 1][j]], [L[i][k], L[i + 1][j], L[i + 1][k]]]; UV += [[rond(j + 1, p), rond(j, p), rond(j, q_)], [rond(j + 1, p), rond(j, q_), rond(j + 1, q_)]]; fin += [c, c]
            F.append([c0, L[-1][k], L[-1][j]]); UV.append([(9000.0, 0.0), rond(j + 1, E[-1][0]), rond(j, E[-1][0])]); fin.append(c)
'''),
])
remplace(C + "patine_cales.py", [
 ('''bout = np.abs((F.N[m] * a).sum(1)) > .80; _B["bout"] = bout;''', '''bout = (D["S"][i] < .035) & (np.abs((F.N[m] * a).sum(1)) > .30); _B["bout"] = bout; _B["phase"] = ph;'''),
 ('''        F.c[m] = F.c[m] * (clair * (1 - .40 * sil) * (1 - .72 * fond))[:, None];''', '''        f3 = _B["phase"] * 4; fil = np.abs(f3 - np.floor(f3) - .5) * 2 * ~_B["bout"]      # filaments dans chaque fil, quatre fois plus fins
        F.c[m] = F.c[m] * (clair * (1 - .30 * sil) * (1 - .09 * fil) * (1 - .72 * fond))[:, None];'''),
])
remplace(C + "famille.py", [
 ('''"ruban_reflechissant": ((.780, .270, .0045), .30, 0,''', '''"ruban_reflechissant": ((.780, .270, .0045), .38, 0,'''),
 ('''"acier_galva": ((.430, .440, .450), .40, 1, .04, .05, ((.60, .60, .60), .25), .055,''', '''"acier_galva": ((.330, .336, .342), .56, 1, .05, .05, ((.42, .42, .42), .20), .055,'''),
])
