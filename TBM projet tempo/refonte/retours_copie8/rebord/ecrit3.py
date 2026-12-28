# bord visible de la glace presque droit cote cabine, plaque avancee, ceinture un peu plus franche (une seule fois)
S="refonte/porte6/src/"; crlf=lambda f:b"\r\n" in open(S+f,"rb").read()[:4000]
def rem(f,*L):
    t=open(S+f,encoding="utf-8",newline="").read(); L=[(a.replace("\n","\r\n"),b.replace("\n","\r\n")) if crlf(f) else (a,b) for a,b in L]
    for a,b in L: assert t.count(a)==1,(f,t.count(a),a[:80])
    for a,b in L: t=t.replace(a,b)
    open(S+f,"w",encoding="utf-8",newline="").write(t)
rem("peau.py",("(-140, 10.40), (-137, 10.38), (-135.8, 10.31), (-134.6, 10.21), (-133.4, 10.06), (-132, 9.87), (-130, 9.60),","(-140, 10.40), (-137, 10.41), (-136, 10.385), (-135, 10.30), (-134, 10.17), (-133, 10.02), (-132, 9.88), (-130, 9.60),"))
rem("pieces6_prise.py",("def _droit(q):",'''def verre6():
    """bord de la glace vu de la cabine : la glace elle-meme (exterieur, inchangee) est bombee de 18 mm en bas, le joint du vrai 960 y est droit (N964BL, p14) ; le joint interieur monte donc de 11 mm au plus aux deux coins et ne garde que 5 mm de fleche"""
    v = K.verre("vitre_porte"); q0 = v.q; y0 = K.exterieur(q0, 12.0)[:, 1]; a = q0[:, 1]; k = np.flatnonzero((y0 < 16.5) & (a > -145) & (a < -117)); t = .13; L = 12.62 - .178 * (a[k] + 130); but = t * np.logaddexp(y0[k] / t, L / t); s = q0[k, 0].copy()
    for _ in range(8): f = lambda s: K.exterieur(np.stack([s, a[k]], 1), 12.0)[:, 1]; y = f(s); s -= np.clip((y - but) / (f(s + .02) - y) * .02, -.5, .5)
    q = q0.copy(); q[k, 0] = s; d = K._doux(q, .45, True); w = _s(np.abs(q - q0).sum(1), .02, .15); g = np.ones(41) / 41; n = len(q); w = np.convolve(np.r_[w[-20:], w, w[:20]], g, "valid"); return Courbe(q * (1 - w)[:, None] + d * w[:, None], True, "verre_vitre_porte6")


def _droit(q):'''))
rem("pieces6_porte.py",('K._MEMO["verre_vitre_porte6"] = K.verre("vitre_porte"); return r','K._MEMO["verre_vitre_porte6"] = PR.verre6(); return r'),
 ("Le bord de la glace, lui, ne bouge pas.","La glace, elle, ne bouge pas ; son bord visible en bas est redresse : pieces6_prise.verre6()."),
 ('''PJ = 1.6                        ''','''def cache_glace(prof_glace, larg=6.0):
    """bande noire tournee vers le DEHORS, contre la glace, la ou le joint interieur monte plus haut que son bord (verre6) : sans elle on verrait de l'exterieur le dos de la garniture"""
    vitre_poignee(); v, w = K.verre("vitre_porte"), K.verre("vitre_porte6"); l = v.stations(12, 5.0); q = v.a(l); d = w.proche(q)[1]; k = np.flatnonzero(d > .4); r = np.r_[k[:1] - 1, k, k[-1:] + 1] % len(l) if (np.diff(k) == 1).all() else np.arange(len(l)); q = q[r]; n = v.normale(l[r]); m = np.clip(d[r], 0, None); f = np.clip(m / 3, 0, 1)
    P = np.stack([K.exterieur(q + n * (1.0 / IN), prof_glace + .5), K.exterieur(q - n * ((m + larg * f) / IN)[:, None], prof_glace + .5)]); return nappe(P, NOIR, -K.normale(q)[None].repeat(2, 0), len(r) == len(l))


PJ = 1.6                        '''),
 ('aj(lambda: joint_glace("vitre_porte", 12.0, 9.2, h=2.3),','aj(lambda: (vitre_poignee(), joint_glace("vitre_porte6", 12.0, 9.2, h=2.3) + cache_glace(9.2))[1],'),
 ("np.linspace(1255, 1270, 7), np.linspace(1278, 1460, 14), [1466, 1469, 1472, 1475, 1478, 1481, 1484, 1487, 1490], np.linspace(1500, 1704, 18)","np.linspace(1288, 1308, 8), np.linspace(1316, 1486, 13), [1491, 1493, 1494.5, 1496, 1498, 1500, 1502, 1504, 1506, 1507.5, 1509, 1512], np.linspace(1520, 1704, 16)"),
 ("[1267, 1350, 1467, 1470, 1473, 1482, 1485, 1488, 1597, 1690, 1726]","[1300, 1400, 1493, 1494.5, 1496, 1506, 1507.5, 1509, 1597, 1690, 1726]"),
 ("[23.5, 23.0, 23, 22.2, 19, 7, 4.4, 3.8, 3.6, 4.0, 5.5]","[23.0, 23.0, 23, 22.6, 21, 6.2, 4.4, 3.8, 3.6, 4.0, 5.5]"),
 ("np.interp(l, [1255, 1267, 1270], [1, .06, 0])","np.interp(l, [1288, 1305, 1308], [1, .06, 0])"),
 ("k = (l > 1269) & (l < 1467);","k = (l > 1307) & (l < 1493);"),("k = (l > 1487) & (l < 1725);","k = (l > 1508) & (l < 1725);"),("A l ~ 1477,","A l ~ 1500,"))
