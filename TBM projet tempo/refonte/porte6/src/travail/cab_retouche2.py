f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_cabine.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('''@une
def haut(c):''','''@une
def boite_masque(c):
    """trou de la petite boite du tuyau de masque : le tour de sa collerette (SIE_023), a 1 mm. Mesure sur le poste monte ; la courbe commune `boite_masque` tombe 68 mm plus bas, a cote de la boite (COURBES_A_VOIR.md)"""
    P = np.array([(18.787, -158.157), (18.603, -161.556), (22.034, -160.838), (22.219, -157.434)]); return K.Courbe(_polygone(P * [c, 1], [.65] * 4), True).decale(1.0)


@une
def haut(c):''')
r('''    ext, tr = K.decoupe("cabine_haut_" + ("g" if c > 0 else "d"))
''','''    ext, tr = K.decoupe("cabine_haut_" + ("g" if c > 0 else "d")); tr = [t for t in tr if not t.nom.startswith("boite_masque")] + [boite_masque(c)]
''')
i=s.index('        c = K.C("boite_masque_" + x);'); j=s.index('        g(morceau("plafond_" + x')
s=s[:i]+'''        k = 1 if x == "g" else -1; L += cuve(boite_masque(k), 0.0, .5) + cuve(K.C("masque_" + x), -7.6, 2.5)          # boite du tuyau et grande coupe du masque : creux noirs et fermes derriere les cuvettes du poste
        c = K.C("masque_" + x); L.append((K.balayage(c, sorted([(t * (1 if c.proche(c.q.mean(0)[None])[1][0] < 0 else -1), e) for t, e in ((-2.5, -3.6), (0, -3.0), (6.5, -4.6))]), vive=80, l=stations(c)), JONC))
        m = K.C("montant_arriere_" + x); b = np.array([K.C("masque_" + x).q[:, 0].min(), K.C("masque_" + x).q[:, 0].max()]); q = m.q; e = 2.5 / IN; dl = np.linspace(0, m.longueur_mm, 6000); sq = m.a(dl)[:, 0]          # le joint et la joue s'arretent de part et d'autre de la coupe
        for z in (sq < b[0], sq > b[1]): jj = dl[z]; g(m.portion(jj.min(), jj.max()))
        for z in (sq < b[0] - e, sq > b[1] + e):
            jj = dl[z]; p = m.portion(jj.min(), jj.max()); q = p.a(stations(p, 45.0)); D = K.epaisseur(q); G = np.stack([K.point(q, -4.0), np.array([K.point(q[i:i + 1], -(D[i] - 4.0))[0] for i in range(len(q))])]); L += grille(G, NOIR, False, vers=[0, 8, -91.6])          # joue vue du poste seulement
'''+s[j:]
r('g(K.C("joint_plafond")); g(K.C("masque_d")); g(K.C("masque_g"))','g(K.C("joint_plafond"))')
r('''def geo_joints():''','''def cuve(c, e0, t, fond=-53.5):
    """creux noir ferme sous l'ouverture c : paroi a t mm en dehors d'elle, de la hauteur e0 au fond (la tole passe a 57 mm au moins)"""
    l = stations(c, 40.0); q = c.a(l) + c.normale(l) * (t / IN) * (1 if c.proche(c.q.mean(0)[None])[1][0] < 0 else -1); m = len(q); o = q.mean(0)[None]; P = np.r_[K.point(q, fond), K.point(o, fond)]; N = K.normale(np.r_[q, o]); F = np.array([(i, (i + 1) % m, m, -1) for i in range(m)])
    if np.cross(P[1] - P[0], P[m] - P[0]) @ N[0] < 0: F = F[:, [1, 0, 2, 3]]
    return grille(np.stack([K.point(q, e0), K.point(q, fond)]), NOIR, vers=K.point(o, fond / 2)[0]) + [(K.Maille(P, N, F, np.r_[q, o] * IN), NOIR)]


def geo_joints():''')
open(f,"w",encoding="utf-8").write(s)
