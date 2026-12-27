# -*- coding: utf-8 -*-
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


change('''def facettes(p):
    """solide a faces planes (Piece) -> sommets, faces, normales et UV par coin, finitions ; faces tournees vers le dehors"""
''', '''def facettes(p, garde=None):
    """solide a faces planes (Piece) -> sommets, faces, normales et UV par coin, finitions ; faces tournees vers le dehors. garde : rangs des faces a conserver (les autres sont noyees dans la piece voisine)"""
''')
change('''    return V, F_, np.array([(a if s else -a) for a, f in zip(n, p.f) for _ in f]), np.array([c for u in p.uv for c in (u if s else u[::-1])], float), list(p.m)
''', '''    g = range(len(F_)) if garde is None else garde; return V, [F_[i] for i in g], np.array([(n[i] if s else -n[i]) for i in g for _ in F_[i]]), np.array([c for i in g for c in (p.uv[i] if s else p.uv[i][::-1])], float), [p.m[i] for i in g]
''')
change('''    """objet Blender d'une liste de morceaux (sommets, faces, normales, UV, finitions)"""
    Fa, o = [], 0
    for g in G: Fa += [tuple(int(i) + o for i in f) for f in g[1]]; o += len(g[0])
    return T._objet(nom, np.concatenate([g[0] for g in G]), Fa,''', '''    """objet Blender d'une liste de morceaux (sommets, faces, normales, UV, finitions), sans les sommets inutilises"""
    Fa, VV, o = [], [], 0
    for g in G: V, Fg = utiles(g[0], g[1]); Fa += [tuple(i + o for i in f) for f in Fg]; VV.append(V); o += len(V)
    return T._objet(nom, np.concatenate(VV), Fa,''')
change('''def hublot(nom, base):
    """glace d'un hublot : vitre exterieure bombee, et vitre interieure teintee a opacite reglable, presque au ras de la garniture"""
''', '''def utiles(V, Fa):
    """sommets employes par les faces, et faces renumerotees"""
    u = np.unique([i for f in Fa for i in f]); r = np.zeros(len(V), int); r[u] = np.arange(len(u)); return np.asarray(V, float)[u], [tuple(int(r[i]) for i in f) for f in Fa]


def verre(k, C, d0, d1, maille, z):
    """lame de verre : ses deux faces, a normales exactes ; sa tranche, cachee sous le joint ou sous le conge, n'est pas modelisee"""
    P, Tr, _, _ = T.triangule(C, (), maille); A, N = k.point(P), k.normale(P); r = Tr[:, ::-1]
    return np.concatenate([A + d1 * N, A + d0 * N]), Tr.tolist() + (r + len(P)).tolist(), np.concatenate([N[Tr].reshape(-1, 3), -N[r].reshape(-1, 3)]), np.concatenate([P[Tr].reshape(-1, 2) + [z * 300, 0], (P[r] * [-1, 1]).reshape(-1, 2) + [2000 + z * 300, 0]]), ["vitre_cabine"] * (2 * len(Tr))


def hublot(nom, base):
    """glace d'un hublot : vitre exterieure bombee, et vitre interieure teintee a opacite reglable, presque au ras de la garniture (dessinee d'abord)"""
''')
change('return lames(base, [(k, leger(k, T.decale(C, .09), .05, 5.0, plan=.035), D_TEINTE, D_TEINTE + .10, (9.0, 9.0), "vitre_cabine"), (k, leger(k, T.decale(c, -.11), .035, 5.0), -.33, -.03, (5.0, 6.0), "vitre_cabine")])', 'return reunit(base, [verre(k, leger(k, T.decale(C, .09), .05, 5.0, plan=.035), D_TEINTE, D_TEINTE + .10, (9.0, 9.0), 0), verre(k, leger(k, T.decale(c, -.11), .035, 5.0), -.33, -.03, (5.0, 6.0), 1)])')
change('((tour_hublot(nom)[1], CADRE_H[:3], [CREME, GRIS]), (leger(k, c, .045, 5.0, plan=.026), [(-.31, -.90)] + CADRE_H[3:], [GRIS] * 3 + ["gris_boitier"])):', '((tour_hublot(nom)[1], CADRE_H[:2], [CREME]), (leger(k, c, .045, 5.0, plan=.026), [(-.30, -.54)] + CADRE_H[2:], [GRIS] * 4 + ["gris_boitier"])):')
change('ax = P.mean((0, 1)); N *= np.sign(((ax - P[1]) * N[1, 0]).sum())', 'N *= np.sign(((P.mean((0, 1)) - P[-2]) * N[-1, 0]).sum())')
change('''    g = [i for i in range(m * n) if i % m in garde]; p.f, p.uv, p.m = ([L[i] for i in g] for L in (p.f, p.uv, p.m)); return p
''', '''    g = [i for i in range(m * n) if i % m in garde]; p.f, p.uv, p.m = ([L[i] for i in g] for L in (p.f, p.uv, p.m)); p.v, p.f = utiles(p.v, p.f); return p
''')
change('eclate=(16 * c, 3, 0), atlas="V"))', 'eclate=(16 * c, 3, 0), atlas="V", ouvert=1))')
change('''[facettes(plaque(k, C, D_PAVE, D_TEINTE + .03, .015, "ecran"))]; etiquette_pave(h, piece, k, b, s)''', '''[facettes(plaque(k, C, D_PAVE, D_TEINTE + .03, .015, "ecran"), [0] + [2 + 2 * i for i in range(len(C))])]; etiquette_pave(h, piece, k, b, s)''')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok")
