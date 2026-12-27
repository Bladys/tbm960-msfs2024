# remplace la partie main courante de mouv_fus_escalier.py
f="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/mouv_fus_escalier.py"
s=open("mouv_avant_rampe.py",encoding="utf8").read()
i=s.index("# ------------------------------------------------------------------ main courante : plan du tube a = A_R"); j=s.index("# ------------------------------------------------------------------ marchepied du pilote")
new='''# ------------------------------------------------------------------ main courante
# Le tube sorti est de biais : son bout va vers le nez de 3,64 deg (axe mesure en trois dimensions sur F-HAHF, N960DH et N2PD). Le mecanisme tourne donc dans un plan lace, qui passe par (x, a) = (X_R, A_R).
# Coordonnees de ce plan : s, horizontale, comptee comme x ; y ; z, distance au plan vers l'arriere. R_T passe de (s, y, z) a H.
# Compromis : sortie, la genouillere est a 0,3 in pres celle de N2PD et de N330KT ; rangee, le tube passe juste entre la porte fermee (x 24,1) et le pivot de la barre. Le vrai pivot du tube est plus dehors, de 0,1 a 1 in selon la profondeur qu'on lui donne (N2PD croisee avec N330KT) : la vraie porte laisse sans doute plus de place.
PSI_R, X_R, A_R = 3.64, 24.2, -197.06
_c, _s = math.cos(PSI_R * RAD), math.sin(PSI_R * RAD); R_T = np.array([[_c, 0, _s, X_R * (1 - _c)], [0, 1, 0, 0], [_s, 0, -_c, A_R - X_R * _s], [0, 0, 0, 1.0]])
A_F = -196.68                                                    # plan de reference des pieces fixes, contre le montant avant (a = constante)
R_PENTE = 33.9; _d = np.array([math.cos(R_PENTE * RAD), -math.sin(R_PENTE * RAD)])
R_P, R_RAC = np.array([22.52, 9.16]), np.array([25.65, 8.74])    # pivot ; centre du bord du tube, contre le col
R_BOUT, R_S = R_RAC + 19.75 * _d, R_RAC + 6.33 * _d              # centre de la boule du bout ; vis de la biellette
R_K, R_I = np.array([26.87, 2.27]), np.array([21.95, -1.02])     # genou, casse de 2 deg sous l'alignement : verrouille par son propre poids ; pivot fixe de la barre, au bout de la potence
ANGLE_R = 62.0                                                   # course du tube
L_BIEL, L_BAR = float(np.hypot(*(R_K - R_S))), float(np.hypot(*(R_I - R_K)))
R_K2 = R_K + (R_I - R_K) / L_BAR * 2.53                          # second axe laiton, au milieu de la barre


def _tour2(p, c, deg):
    p, c = np.asarray(p, float), np.asarray(c, float); d = p - c; k, s = math.cos(deg * RAD), math.sin(deg * RAD); return c + np.array([k * d[0] - s * d[1], s * d[0] + k * d[1]])


def _genou(q):
    """q = (tube, barre) en radians : S, K, defaut de longueur de la biellette et son gradient."""
    S = _tour2(R_S, R_P, q[0] / RAD); e = np.array([math.cos(q[1]), math.sin(q[1])]); K = R_I + L_BAR * e; d = S - K; p = S - R_P
    return S, K, d @ d - L_BIEL ** 2, np.array([2 * (d[1] * p[0] - d[0] * p[1]), -2 * L_BAR * (d[1] * e[0] - d[0] * e[1])])


def _ferme_boucle(q):
    for _ in range(12):
        *_x, g, G = _genou(q); q = q - g * G / (G @ G)
        if abs(g) < 1e-13: break
    return q


def _chemin(n=600):
    """Suite des positions (tube, barre), de rangee a sortie. Ni l'un ni l'autre ne convient seul comme parametre : la barre est presque au bout de sa course quand le tube est range, et le tube repart de 0,1 deg en arriere quand le genou passe l'alignement."""
    S = _tour2(R_S, R_P, -ANGLE_R); d = R_I - S; D = float(np.hypot(*d)); x = (L_BIEL ** 2 + D * D - L_BAR ** 2) / (2 * D); u = d / D; K = S + u * x + np.array([u[1], -u[0]]) * math.sqrt(L_BIEL ** 2 - x * x)
    q = _ferme_boucle(np.array([-ANGLE_R * RAD, math.atan2(*(K - R_I)[::-1])])); fin = np.array([0.0, math.atan2(*(R_K - R_I)[::-1])]); T = [q]; v = np.array([1.0, 0.0]); h = 1.6 / n
    while len(T) < 4 * n:
        G = _genou(q)[3]; t = np.array([G[1], -G[0]]) / np.hypot(*G); t = t if t @ v > 0 else -t; r = _ferme_boucle(q + h * t)
        if (fin - r) @ t <= 0: break
        T.append(r); q, v = r, t
    return np.array(T + [fin])


_CH = _chemin(); _LCH = np.r_[0, np.cumsum(np.hypot(*np.diff(_CH, axis=0).T))]; _LCH /= _LCH[-1]


def angles_rampe(c):
    """angles (tube, barre) en radians quand la rampe est sortie de la fraction c ; tube : 0 sorti."""
    if c <= 0: return _CH[0]
    if c >= 1: return _CH[-1]
    return _ferme_boucle(np.array([np.interp(c, _LCH, _CH[:, 0]), np.interp(c, _LCH, _CH[:, 1])]))


def genou(c):
    """positions (vis S, genou K) dans le plan de la rampe quand elle est sortie de la fraction c."""
    return _genou(angles_rampe(c))[:2]


def _plan(p0, q0, p1, q1):
    """4x4, dans le plan (s, y) : deplacement qui amene le segment p0 q0 sur p1 q1."""
    t = math.degrees(math.atan2(*(q1 - p1)[::-1]) - math.atan2(*(q0 - p0)[::-1])); R = _rx("z", t); return _h(R, np.r_[p1, 0] - R @ np.r_[p0, 0])


_RTi = np.linalg.inv(R_T)


def place_rampe(groupe, c):
    """4x4 (H) qui amene une piece dessinee SORTIE a la position de l'avancement c."""
    S, K = genou(c); return R_T @ (_plan(R_P, R_S, R_P, S) if groupe == "RAMPE" else _plan(R_S, R_K, S, K) if groupe == "RAMPE_BIELLE" else _plan(R_I, R_K, R_I, K)) @ _RTi


RAMPE = ("RAMPE", "RAMPE_BIELLE", "RAMPE_BARRE")
FERME.update({g: place_rampe(g, 0) for g in RAMPE})
_or = lambda g, p: tuple(round(float(v), 4) for v in F.applique(FERME[g], F.applique(R_T, np.r_[np.asarray(p, float)[:2], 0])))

'''
s=s[:i]+new+s[j:]
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('''Main courante. Le tube tourne autour de P ; la biellette S-K et la barre K-I, alignees quand le tube est sorti, se plient genou en haut, vers la cabine, quand il descend.''','''Main courante. Le tube tourne autour de P, dans un plan un peu lace vers le nez ; la biellette S-K et la barre K-I, presque alignees quand le tube est sorti, se plient genou en haut, vers la cabine, quand il descend.''')
r('origine=_t((*R_P, A_R))','origine=_or("RAMPE", R_P)'); r('origine=_o("RAMPE_BIELLE", R_S, A_R)','origine=_or("RAMPE_BIELLE", R_S)'); r('origine=_t((*R_I, A_R))','origine=_or("RAMPE_BARRE", R_I)')
# marchepied : porte fermee, la plaque argentee de la porte le repousse de 2 deg vers la cabine ; il reprend sa place des que la porte s'ecarte
r("""_Ti = np.linalg.inv(MP_T)


def place_mp(groupe, haut=1.0, bas=1.0):
    \"\"\"4x4 (H) : deplacement depuis l'etat deploye. haut, bas : avancements 0 (releve, replie) a 1 (deploye).\"\"\"
    M = tourne(MP_A, MP_BASCULE * (1 - haut)); return MP_T @ (M @ tourne(MP_P1, MP_DEPLI * (1 - bas)) if groupe == "MP_BAS" else M) @ _Ti


FERME.update({g: place_mp(g, 0, 0) for g in ("MP_HAUT", "MP_BAS")})""",
"""MP_SERRE, MP_LACHE = (2.0, -1.0), .13                            # porte fermee, sa plaque argentee repousse le marchepied vers la cabine : degres en plus pour la section haute, pour les jambes ; fraction de l'ouverture de la porte qui le relache
_Ti = np.linalg.inv(MP_T)


def place_mp(groupe, haut=1.0, bas=1.0, serre=0.0):
    \"\"\"4x4 (H) : deplacement depuis l'etat deploye. haut, bas : avancements 0 (releve, replie) a 1 (deploye). serre : 1 porte fermee, 0 des qu'elle ne le touche plus (l'etat releve cale sur F-HAHF).\"\"\"
    M = tourne(MP_A, MP_BASCULE * (1 - haut) + MP_SERRE[0] * serre); return MP_T @ (M @ tourne(MP_P1, MP_DEPLI * (1 - bas) + MP_SERRE[1] * serre) if groupe == "MP_BAS" else M) @ _Ti


FERME.update({g: place_mp(g, 0, 0, 1) for g in ("MP_HAUT", "MP_BAS")})""")
r("""out.update({g: place_mp(g, p["marchepied"], p["echelle"]) for g in ("MP_HAUT", "MP_BAS")})""", """out.update({g: place_mp(g, p["marchepied"], p["echelle"], 1 - F.doux(p["porte"] / MP_LACHE)) for g in ("MP_HAUT", "MP_BAS")})""")
r("jusqu'a buter sur l'axe du bout des montants.\"\"\"", "jusqu'a buter sur l'axe du bout des montants.\n  Porte fermee, la plaque argentee de la porte le repousse de 2 deg vers la cabine ; il reprend sa place pendant les premiers 13 % de l'ouverture de la porte.\"\"\"")
open(f,"w",encoding="utf8").write(s); print("ecrit",len(s))
