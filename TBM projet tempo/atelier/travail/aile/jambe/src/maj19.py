R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
i=s.index("def _monte(f):"); j=s.index("def champ_fut():")
s=s[:i]+'''_pas = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def _monte(f):
    """les ressauts du manchon ne sont pas a hauteur constante : devant, celui du haut monte rejoindre l'arete du flasque [M] photo Daher b ; derriere, il descend de .88 et celui du bas monte de .42 [M] photo AVEX arriere"""
    X, Y = np.array([(0, 0)] + [(d, h - 4.50) for d, h in CRETE[:5]]).T

    def g(Q):
        h = Q[:, 1]; a = _pas(-Q[:, 2] / 1.5); H = h - _pas((h - 2.2) / 2) * (1 - _pas((h - 5.3) / 1.8)) * np.interp(Q[:, 2], X, Y) + a * (.88 * _pas((h - 2.0) / 1.2) * (1 - _pas((h - 5.0) / 1.7)) - .42 * _pas((h - .2) / 1.0) * (1 - _pas((h - 2.2) / .9)))
        return f(np.column_stack([Q[:, 0], H, Q[:, 2]])) * .9 * (1 - .5 * a * _pas((h - 1.6) / .5) * (1 - _pas((h - 3.0) / .6)))
    return g


def _descend(f, k, h0, l):
    """deplace vers le bas (k > 0) la partie arriere d'une forme, sous la hauteur h0 + l"""
    return lambda Q: f(np.column_stack([Q[:, 0], Q[:, 1] + k * (np.sqrt(Q[:, 2] ** 2 + .12) - Q[:, 2] - .35) / 2 * (1 - _pas((Q[:, 1] - h0) / l)), Q[:, 2]]))


'''+s[j:]
r("fut = union(union(manchon, haut, r=.16), fd.tore(repere((0, 7.70, 0), (0, math.cos(t), -math.sin(t)), UX) @ np.eye(4), 2.29, .155), r=.10); fut = union(fut, fd.tore(repere((0, 10.55, 0), UY, UX), 2.27, .13), r=.10)",
  "bas = lambda f_: _descend(f_, .35, 7.9, 1.6); fut = union(union(manchon, bas(haut), r=.16), bas(fd.tore(repere((0, 7.70, 0), (0, math.cos(t), -math.sin(t)), UX) @ np.eye(4), 2.29, .155)), r=.10); fut = union(fut, _descend(fd.tore(repere((0, 10.55, 0), UY, UX), 2.27, .13), -.13, 20, 1), r=.10)      # derriere, le cordon du bas plonge sous le bossage et celui du haut se releve un peu [M] photo AVEX arriere")
r("bas = plan(P(0, 10.55, 0), (0, -1, 0)); h0, k = BORD_OUV","bas = plan(P(0, 10.80, 0), (0, -1, 0)); h0, k = BORD_OUV")
r("f = union(f, cylindre(P(VT[0], VT[1], .46), P(VT[0], VT[1], VT[2] + .77), 1.42, .15), r=.32);","f = union(f, union(cylindre(P(VT[0], VT[1], -1.32), P(VT[0], VT[1], VT[2] + .77), 1.42, .15), cylindre(P(VT[0], VT[1], .15), P(VT[0], VT[1], -1.6), .88, .08), r=.12), r=.32);")
r('"JAMBE_FUT", 6750, dep=(_monte,))','"JAMBE_FUT", 6600, dep=(_monte, _descend))')
r("    # bossage de l'oeil de tige du verin\n","    # bossage de l'oeil de tige du verin : gros cylindre derriere [M] photo AVEX arriere, bout avant de .88 de rayon [M] photo Daher b, vu par la fenetre\n")
r('z0 = VT[2] - .46\n','z0 = VT[2] - .15\n')
r("q = revolution([(z0 - .34, 0), (z0 - .34, .20), (z0 - .50, .20), (z0 - .50, .50), (z0 - .47, .53), (z0 - .10, .53), (z0 - .08, .66), (z0 + .03, .66), (z0 + .03, r),","q = revolution([(z0 - .34, 0), (z0 - .34, .27), (z0 - .50, .27), (z0 - .50, .47), (z0 - .47, .50), (z0 - .10, .50), (z0 - .08, .62), (z0 + .03, .62), (z0 + .03, r),")
# ---- arriere du collier
r("AZ_VALVE, AZ_BOUCHON, AZ_PLAQUE, AZ_BOSSE = 262, 262, 287, 208                            # valve, bouchon ovale et plaque a l'arriere du collier [M] AVEX arriere ; petit bossage [P] photo Daher b",
  "AZ_VALVE, AZ_BOUCHON, AZ_PLAQUE, AZ_BOSSE = 271.4, 271.7, 291.5, 208; E_VALVE, E_BOUCHON, E_PLAQUE = 11.72, 10.48, 12.17      # valve, bouchon ovale et plaque a l'arriere du collier, hauteurs au-dessus de l'essieu [M] photo AVEX arriere, camera calee ; petit bossage [P] photo Daher b")
r("f = union(f, cylindre(P(0, 11.35, 0) + n * 1.6, P(0, 11.35, 0) + n * 2.36, .62, .08), r=.15)      # plage de la valve","f = union(f, cylindre(P(0, E_VALVE, 0) + n * 1.6, P(0, E_VALVE, 0) + n * 2.23, .50, .03), r=.05)      # plage de la valve")
r("return valve().T(repere(P(0, 11.35, 0) + n * 2.36, n, UY))","return valve(base=.46).T(repere(P(0, E_VALVE, 0) + n * 2.23, n, UY))")
r('def valve(fin="anodise_noir"):','def valve(fin="anodise_noir", base=.36):'); r('revolution([(-.05, 0), (-.05, .36), (.06, .36), (.09, .33), (.09, 0)], 20, "noir_satin")','revolution([(-.05, 0), (-.05, base), (.06, base), (.09, base - .03), (.09, 0)], 20, "noir_satin")')
r("M = repere(P(0, 10.42, 0) + n * 2.12, n, UY); return q + bloc([(x * 1.2, y * .95) for x, y in C]","M = repere(P(0, E_BOUCHON, 0) + n * 2.12, n, UY); return q + bloc([(x * 1.36, y * 1.26) for x, y in C]")
r('G.ESSIEU + P(0, 11.78, 0) + _nc * 2.17, _nc, np.cross(UY, _nc), 1.05, .70,','G.ESSIEU + P(0, E_PLAQUE, 0) + _nc * 2.17, _nc, np.cross(UY, _nc), 1.32, .88,')
r("H0.tolist(), B0.tolist(), S0.tolist(),","H0.tolist(), B0.tolist(), S0.tolist(), E_VALVE, AZ_VALVE, AZ_BOSSE,")
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
