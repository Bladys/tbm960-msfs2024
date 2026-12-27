# premiere passe : normales ponderees, fond de niche, coin avant, poche, tablette, sangle
F="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/pieces_fus_porte_cabine.py"
s=open(F,encoding="utf-8",newline="").read(); crlf="\r\n" in s; s=s.replace("\r\n","\n")
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def bloc_(deb,fin,neuf):
    global s
    i=s.index(deb); j=s.index(fin,i+5); s=s[:i]+neuf+s[j:]
# --- normales
bloc_("def _soude(o, seuil=24.0):","def poutre():",'''def _soude(o, seuil=24.0):
    """normales des pieces moulees : les coins voisins d'un meme sommet dont les normales different de moins de `seuil` degres partagent leur moyenne, ponderee par l'aire des faces : un grand plan garde sa normale jusqu'a son bord et c'est l'arrondi qui tourne, sans eventail de triangles clairs ; les aretes vives restent nettes et le jeu ne recoit plus deux sommets la ou un seul suffit."""
    me = o.data; n = len(me.loops); v = np.empty(n, np.int64); me.loops.foreach_get("vertex_index", v); N = np.empty(3 * n, np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3).astype(float); c = math.cos(math.radians(seuil)); ordre = np.argsort(v, kind="stable"); b = np.r_[0, np.nonzero(np.diff(v[ordre]))[0] + 1, n]
    X_ = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", X_); X_ = X_.reshape(-1, 3)[v].reshape(-1, 3, 3); p = np.repeat(np.linalg.norm(np.cross(X_[:, 1] - X_[:, 0], X_[:, 2] - X_[:, 0]), axis=1), 3) + 1e-12
    for i, j in zip(b[:-1], b[1:]):
        k = ordre[i:j]; libre = np.ones(len(k), bool)
        while libre.any():
            q = np.nonzero(libre)[0]; G_ = N[k[q]]; s = G_ @ G_.T > c; g = q[s[np.argmax((s * p[k[q]]).sum(1))]]; m = (N[k[g]] * p[k[g]][:, None]).sum(0); N[k[g]] = m / max(np.linalg.norm(m), 1e-12); libre[g] = False
    me.normals_split_custom_set(N.tolist()); me.update(); return o


''')
# --- fond de niche lisse, bossages a conges reguliers
r('''    b = lambda s, h, l: h * rampe(-s, 0, l)
    return np.max([b(_boite(y, a, -30, -9.1, -202.45, -190, .95), .36, .15), b(_boite(y, a, -30, -7.6, -210.2, -205.3, 1.0), .30, .42), b(_boite(y, a, -12.9, -11.55, -230, -216.9, .5), .36, .14), b(_boite(y, a, -30, -12.2, -217.3, -213.7, .5), .30, .14), b(_boite(y, a, 3.8, 30, -230, -215.9, .35), .34, .14)], 0)''',
'''    b = lambda s, h, l: h * rampe(-s, 0, l)
    return np.max([b(_boite(y, a, -30, -9.1, -202.45, -190, .95), .35, .36), b(_boite(y, a, -30, -7.6, -210.2, -205.3, 1.0), .35, .36), b(_boite(y, a, -12.9, -11.35, -230, -216.7, .62), .35, .36), b(_boite(y, a, -30, -12.0, -217.5, -213.5, .62), .35, .36), b(_boite(y, a, 3.6, 30, -230, -215.7, .62), .35, .36)], 0)''')
r('''def x_fond(y, a):
    """fond du renfoncement ou se range l'escalier."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return X_ESC(y, np.clip(a, -219.6, -200.4)) + .02 + CREUX_N - relief(y, a)''',
'''_yf = np.linspace(-22, 14, 361); _xf = np.convolve(np.pad(X_ESC(_yf, -210.0), 40, "edge"), (lambda g: g / g.sum())(np.exp(-.5 * (np.arange(-40, 41) * .1 / 1.5) ** 2)), "valid"); _XF = _courbe(_yf, _xf + max(0, float((X_ESC(_yf, -210.0) - _xf).max())))      # gabarit de l'escalier sans ses plis, jamais en deca de lui
def x_fond(y, a):
    """fond du renfoncement ou se range l'escalier : nappe douce, dont les bossages rejoignent le gabarit."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return np.interp(y, *_XF) + X_ESC(0.0, np.clip(a, -219.6, -200.4)) - X_ESC(0.0, -210.0) + .02 + CREUX_N - relief(y, a)''')
# --- caisson
bloc_("def champ_caisson(P):","CREUX_N, AF_NICHE",'''def champ_caisson(P):
    """garniture avant d'une seule piece : montant, bandeau, parois et fond du renfoncement avec ses bossages, grand conge du bas."""
    x, y, a = P.T; xs, nx = x_peau(y, a), n_x(y, a); d = (x - xs) * nx; xf = x_fond(y, a); s1 = S1Y(a); w = w_bande(x, y, a) + .03
    pied = np.where(a > -205.0, np.interp(x, *_PIED) - y, w); corps = _smax(x_face(y, a) - x, pied, r=.5); corps = _smax(corps, np.minimum(d + 1.30, (x - xf - .14) * .95), AF_SEP - a, a - AF_AV, y - (Y_TAB - EP_TAB - .01), r=.09)
    q = _smax((x - xf) * .96, np.minimum(s1 + .05 - y, -w), r=1.9); q = _smax(q, a - NICHE[0], NICHE[1] - a, y - AF_NICHE, r=.32); return np.maximum(_smaxv(corps, -q, .06 + .10 * rampe(y, -14.0, -11.0) + .12 * rampe(a, -201.6, -200.8)), -_CYL[2](P))      # le vide du renfoncement descend sous la bande noire : la joue du montant file d'un seul plan jusqu'a son pied arrondi
''')
# --- bosse : mur sans cuvette, poche creusee
import re
T={-222.0:[21.30,21.30,21.20,21.05],-223.5:[21.75,21.92,21.90,21.78],-226.0:[21.83,22.02,22.03,21.92],-229.0:[21.71,21.92,21.94,21.82],-232.0:[21.36,21.58,21.62,21.57],-234.6:[20.70,20.88,21.00,21.08]}
for k,v in T.items():
    m=re.search(r"%s: \[([^\]]*)\]"%re.escape(repr(k)),s[s.index("_BT = {"):]); L=[t.strip() for t in m.group(1).split(",")]; L[10:14]=["%.2f"%t for t in v]; o=m.group(0); r(o,"%r: [%s]"%(k,", ".join(L)))
r('''    a = np.linspace(-236.2, -221.6, 19); return B.boudin(_ligne_rebord(a), np.interp(a, [-236.2, -235.0, -222.9, -221.6], [.10, .25, .25, .10]))''',
'''    a = np.linspace(-236.2, -221.6, 25); return B.boudin(_ligne_rebord(a), .08 + .32 * np.sin(np.pi * np.clip((a + 236.2) / 14.6, 0, 1)) ** .55)


C_POCHE = (-228.95, 5.75, 1.75, 3.85)                            # poche d'accoudoir : milieu, demi-longueur, hauteur du plus large, fleche de l'arche


def _arche(y, a, b=0.0):
    """distance signee au contour en demi-lune de la poche ; b : retrait."""
    a0, l, y0, h = C_POCHE; u, v = (a - a0) / (l - b), np.maximum(y - y0, 0) / (h - b); k = np.hypot(u, v); return (k - 1) * np.maximum(k, .2) / np.maximum(np.hypot(u / (l - b), v / (h - b)), .02)


def fond_poche(y, a):
    """fond de la poche, un peu avant la limite des garnitures."""
    return np.minimum(22.98, x_peau(y, a) - 1.42 / n_x(y, a))


def champ_poche(P):
    """vraie poche : demi-lune creusee dans le mur, qui descend derriere le bourrelet ; la main passe entre lui et le coussin [M] rebord de la photo de la cabine et creux de N960DH, profondeur [E]."""
    x, y, a = P.T; r0 = np.interp(a, _RB_[:, 2], _RB_[:, 0]); return _smax(_arche(y, a), x - fond_poche(y, a), -.55 - y, np.minimum(r0 + .22 - x, 2.0 - y), r=.22)''')
r("    q = B._u2(q, _BOUR[0](P), .10); q = _smax(q, d + 1.30,","    q = _smax(q, -champ_poche(P), r=.17); q = B._u2(q, _BOUR[0](P), .12); q = _smax(q, d + 1.30,")
r('''np.interp(a, [-236.2, -235.4, -234.4, -223.4, -222.4, -221.6], [.30, .16, .10, .10, .16, .30]), y + .06, a], 1)
''','''np.interp(a, [-236.2, -235.4, -234.4, -223.4, -222.4, -221.6], [.30, .20, .14, .14, .20, .30]), y + .06, a], 1)
_RB_ = _ligne_rebord(np.linspace(-236.2, -221.6, 60))
''')
bloc_("_ACO = -228.95","def _uv_vrais",'''_ACO = C_POCHE[0] + (C_POCHE[1] - .16) * np.sin(np.radians(np.linspace(-90, 90, 19)))      # stations du coussin, serrees aux deux bouts


def _coupe_coussin(a):
    """section du coussin de l'accoudoir a la station a : treize points, du bas de l'assise au haut du dossier puis par derriere ; un filet d'ombre le separe du bord de la poche."""
    a0, l, y0, h = C_POCHE; t = min(abs(a - a0) / (l - .14), .999); c = math.sqrt(1 - t * t); y1 = y0 - .30 + (h - .14 + .30) * c; yb = -.20; g = .60 * c ** .55 + .02; f = lambda v: yb + (y1 - yb) * v; u = lambda v, k: (float(fond_poche(f(v), a)) + .03 - g * k, f(v), a)
    return [u(0, .10), u(.03, .62), u(.12, .92), u(.28, 1.0), u(.46, .98), u(.64, .90), u(.80, .74), u(.91, .52), u(.975, .28), u(1.0, .06), u(1.0, -.05), u(.5, -.05), u(0, -.05)]


''')
r("coussin clair de la poche d'accoudoir : assise derriere le bourrelet, puis dossier en demi-lune contre le fond de la poche, sous le bouton de deverrouillage [E] demande du joueur (richesse de 930_8), poche et bourrelet [M].","coussin clair et bombe au fond de la poche d'accoudoir, en demi-lune, derriere le bourrelet que la main saisit, sous le bouton de deverrouillage [E] demande du joueur (richesse de 930_8), poche et bourrelet [M].")
r("return lisse(_uv_vrais(loft(S_, \"cuir_clair\"), S_, 5), 60)","return lisse(_uv_vrais(loft(S_, \"cuir_clair\"), S_, 4), 60)")
# --- joue
bloc_("def joue_arriere():","def champ_bosse(P):","")
r(' + plaque_flanc() + joue_arriere(), "PC_RETOUR")',' + plaque_flanc(), "PC_RETOUR")')
# --- grilles
r('4900, soude=37.0, fin=FIN_BAS, pas=.08, vif=.012, zones','4900, soude=40.0, fin=FIN_BAS, pas=.06, vif=.25, zones')
r('"PC_GARNI_BOSSE", 5150, fin=FIN_BAS, pas=.08, vif=.012)','"PC_GARNI_BOSSE", 5150, soude=40.0, fin=FIN_BAS, pas=.06, vif=.25)')
r('"PC_POUTRE", 2900, soude=37.0, fin="interieur_noir", pas=.08, vif=.012)','"PC_POUTRE", 2900, soude=37.0, fin="interieur_noir", pas=.07, vif=.12)')
# --- poutre au ras de la joue du montant
r("t = rampe(a, -199.5, -199.2);","t = rampe(a, -199.82, -199.62);")
# --- tablette fermee, bout arrondi
bloc_("def tablette():","def coussin(contour,",'''def tablette():
    """tablette plaquee, dans la matiere de celles de la cabine : large au droit de l'escalier, avec un S a chaque bout, etroite au droit de la bosse, bout arriere arrondi au nu de la garniture claire ; filet metallique clair sur son arete. Deux solides fermes : (tablette, filet) [M] F-HAHF, N960TL."""
    ar = float(pts(lieu(Y_TAB, "ar"), float(E_AR(Y_TAB)), 0)[0, 2]) + .02; rb = .55; fb = ar + rb * (1 - np.sin(np.radians([0, 25, 45, 62, 78, 90])))
    a = np.concatenate([[AF_TAB, -199.6, -201.6, -204.0], np.linspace(-207.5, -217.5, 4), [-218.6, -219.1, -219.6, -220.3, -221.0, -221.8, -222.6, -223.2, -223.8, -224.6], np.linspace(-227.5, -235.8, 3), fb]); x = x_tab(a); x = np.where((a < -199.5) & (a > -224.5), (x_tab(a - .3) + x + x_tab(a + .3)) / 3, x); x = x + rb * (1 - np.sqrt(np.clip(1 - (np.clip(ar + rb - a, 0, rb) / rb) ** 2, 0, 1))); w = x_peau(Y_TAB, a) - 2.5 / n_x(Y_TAB, a); y, e = Y_TAB, EP_TAB
    p = loft([np.array([(w[i], y, v), (x[i] + .20, y, v), (x[i] + .06, y - .03, v), (x[i] + .02, y - .13, v), (x[i], y - e + .10, v), (x[i] + .05, y - e + .02, v), (x[i] + .12, y - e, v), (w[i], y - e, v)]) for i, v in enumerate(a)], FIN_TAB)
    f = loft([np.array([(x[i] + .20, y - .03, v), (x[i] + .19, y + .022, v), (x[i] + .08, y + .018, v), (x[i] - .015, y - .055, v), (x[i] - .015, y - .125, v), (x[i] + .04, y - .145, v)]) for i, v in enumerate(a)], "inox_poli"); return lisse(p, 42), lisse(f, 42)


''')
r('''ajoute(_garde(q, FIN_TAB), "PC_TABLETTE", "PORTE_CABINE", "Tablette de la porte en %s, dans le prolongement de celle de la cabine" % MAT_TAB, "[P] [M]", (-16, 3, 0), "X", ouvert=1); ajoute(_garde(q, FIN_TAB, False), "PC_TABLETTE_FILET", "PORTE_CABINE", "Filet métallique clair sur l'arête de la tablette de la porte", "[P] [M]", (-16, 3, 0), "P", ouvert=1)          # les deux se completent : bord ouvert voulu
    else: ajoute(q, ''','''ajoute(q[0], "PC_TABLETTE", "PORTE_CABINE", "Tablette de la porte en %s, dans le prolongement de celle de la cabine" % MAT_TAB, "[P] [M]", (-16, 3, 0), "X"); ajoute(q[1], "PC_TABLETTE_FILET", "PORTE_CABINE", "Filet métallique clair sur l'arête de la tablette de la porte", "[P] [M]", (-16, 3, 0), "P")
    else: ajoute(q[0] + q[1], ''')
bloc_("def _garde(P, fin, avec=True):","def tablette():","")
r('_trajet(lieu(Y_TAB - .10, "ar"), s1)','_trajet(lieu(Y_TAB - .30, "ar"), s1)')
# --- sangle
r('''    def bande(Q, l, e, h, fin):
        f = np.array(G.souple([(y, a, 0) for y, a in Q], .55))[:, :2]; n = len(f); M_ = [rep_niche(y, a) for y, a in f]; t = np.gradient(f, axis=0); S_ = []; s = np.linspace(0, 1, n); hh = h * np.sin(np.pi * s) ** .8; bo = np.interp(s, [0, .04, .96, 1], [.86, 1, 1, .86])
        for m, (dy, da), z, k in zip(M_, t, hh, bo): u = m[:3, 1] * dy + m[:3, 0] * da; u /= np.linalg.norm(u); w = np.cross(m[:3, 2], u); S_.append([m[:3, 3] + k * x * w + (zz + z) * m[:3, 2] for x, zz in ((-l / 2, -.01), (-l / 2, e * .6), (-l / 2 + .035, e), (l / 2 - .035, e), (l / 2, e * .6), (l / 2, -.01))])
        return loft(S_, fin)
    p = p + bande([(4.0, -215.2), (2.4, -214.1), (0.0, -214.45), (-2.3, -215.1), (-4.6, -215.55), (-7.0, -215.75), (-8.9, -215.35), (-10.3, -214.75), (-12.0, -214.85)], .44, .065, 0, "peinture_noire") + bande([(-4.1, -215.42), (-5.3, -214.55), (-6.8, -214.05), (-8.2, -214.35), (-9.3, -215.12)], .30, .075, .13, "cuir_noir")
    p = p + bloc(rect(.30, .86, .12, 0, 0, 30), -.02, .05, .018, "noir_satin").T(rep_niche(4.15, -215.35) @ rot("Z", 35)) + bloc(rect(1.62, .50, .14, 0, 0, 30), -.02, .055, .02, "noir_satin").T(rep_niche(-10.78, -216.65))
    for v in (-216.12, -217.18): p = p + _vis(.135, "visserie", 12).T(rep_niche(-10.78, v, .054))
    return lisse(p, 40)
''','''    f, _ = _ligne_sangle()
    for i, sg in ((0, 1), (-1, -1)):      # attache vissee a chaque bout : platine anodisee a deux vis, barrette qui pince la sangle
        t = f[1] - f[0] if i == 0 else f[-1] - f[-2]; M_ = rep_niche(*f[i]) @ rot("Z", math.degrees(math.atan2(-t[1], t[0])) if False else 0) ; y, a = f[i]
        p = p + bloc(rect(1.62, .92, .20, 0, 0, 30), -.03, .055, .022, "anodise_gris").T(M_ @ tra(0, .30 * sg, 0)) + bloc(rect(1.16, .24, .10, 0, 0, 30), .05, .20, .03, "anodise_gris", bas=.02).T(M_ @ tra(0, 0, 0))
        for v in (-.62, .62): p = p + _vis(.125, "visserie", 12).T(M_ @ tra(v, .46 * sg, .054))
    p = p + bloc(rect(1.62, .50, .14, 0, 0, 30), -.02, .055, .02, "noir_satin").T(rep_niche(-10.78, -217.95 + .0))
    for v in (-.53, .53): p = p + _vis(.135, "visserie", 12).T(rep_niche(-10.78, -217.95 + v, .054))
    return lisse(p, 40)


Q_SANGLE = [(2.9, -214.2), (1.4, -213.95), (-.6, -213.85), (-2.6, -214.0), (-4.6, -214.2), (-6.4, -214.25), (-7.9, -214.1)]


def _ligne_sangle(pas=.55):
    """axe de la sangle de tirage sur le fond du renfoncement, (y, a), et sa hauteur au-dessus du fond : elle est cousue a plat aux deux bouts et baille en boucle au milieu, la ou la main la prend."""
    f = np.array(G.souple([(y, a, 0) for y, a in Q_SANGLE], pas))[:, :2]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; s /= s[-1]; return f, .05 + 1.05 * rampe(s, .20, .42) * (1 - rampe(s, .62, .84))


def sangle_niche():
    """sangle de tirage plate, tissee, de 23 mm de large et 2 mm d'epaisseur, avec sa boucle [M] place et forme en S : F-HAHF, N960DH, figure 7.2.4 ; largeur et attaches [E]."""
    f, h = _ligne_sangle(); M_ = np.array([rep_niche(y, a) for y, a in f]); P = M_[:, :3, 3] + h[:, None] * M_[:, :3, 2]; l, e = .92, .040
    return RB.ruban(P, M_[:, :3, 2], "sangle_sombre", section=[(-l / 2, -e), (-l / 2 - .012, 0), (-l / 2, e), (0, e + .012), (l / 2, e), (l / 2 + .012, 0), (l / 2, -e)])
''')
r('''    q = garniture_basse(); ajoute(q[0], "PC_GARNI_BAS"''','''    L_.append(RB.dict_ruban("PC_SANGLE", "PORTE_CABINE", sangle_niche(), "sangle_sombre", "Sangle de tirage tissée du renfoncement, à plat aux deux bouts, en boucle au milieu", "[M] [E]", eclate=(-9, 0, 0), ouvert=1))
    q = garniture_basse(); ajoute(q[0], "PC_GARNI_BAS"''')
open(F,"w",encoding="utf-8",newline="").write(s.replace("\n","\r\n") if crlf else s); print("ok",crlf)
