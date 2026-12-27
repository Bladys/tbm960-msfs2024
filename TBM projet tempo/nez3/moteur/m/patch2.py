import io
D='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/moteur/src/'
def fichier(n, subs):
    s=io.open(D+n,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
    for a,b in subs:
        a=a.replace('\n',nl); b=b.replace('\n',nl); assert s.count(a)==1,(n,s.count(a),a[:100]); s=s.replace(a,b)
    io.open(D+n,'w',encoding='utf-8',newline='').write(s); print(n,len(subs))
fichier('pieces_moteur.py',[
('''    p = p + rev([(-.36, .84), (-.36, 1.33), (-.31, 1.38), (.02, 1.38)], 48, "acier_usine") + rev([(.6, .82), (-.36, .84)], 32, "acier_usine")
''','''    p = p + rev([(-.40, 0), (-.40, 1.28), (-.34, 1.34), (.02, 1.34)], 48, "acier_usine")                                    # centrage plein, sans alesage : vues officielles de face et de trois quarts
'''),
('''    f = "fonte_grise"
    lob = polaire_lobes(2.62, [(18 + 36 * i, 9, .32) for i in range(10)], 160)
    p = disque(lob, 1.90, 2.80, [cercle(0, 0, 1.64, 48)], f, c=.06) + rev([(1.90, 2.50), (1.84, 2.42), (1.84, 1.86), (1.93, 1.72), (1.93, 1.63)], 64, f)
    p = p + couronne(ecrou(.17, tige_=.05), 10, 1.90, 2.72, 18)
    bride = polaire_lobes(3.12, [(22.5 + 45 * i, 15.5, .38) for i in range(8)] + [(90, 9, .30)], 160)
    p = p + disque(bride, 2.76, 3.30, [cercle(0, 0, 2.30, 40)], f, c=.06) + rev([(3.24, 3.0), (3.24, 3.46), (3.29, 3.52), (3.56, 3.52), (3.56, 3.0)], 72, f)
    p = p + couronne(vis12(.27), 8, 2.76, 3.13, 22.5)
''','''    f = "fonte_reducteur"
    lob = polaire_lobes(2.44, [(18 + 36 * i, 9.5, .32) for i in range(10)], 160)                                                     # couvercle festonne : une oreille par ecrou
    p = disque(lob, 1.90, 2.80, [cercle(0, 0, 1.64, 48)], f, c=.06) + rev([(1.90, 2.34), (1.84, 2.26), (1.84, 1.86), (1.93, 1.72), (1.93, 1.63)], 64, f)
    p = p + couronne(ecrou(.17, tige_=.05), 10, 1.90, 2.55, 18)
    bride = polaire_lobes(3.52, [(22.5 + 45 * i, 13, .10) for i in range(8)] + [(90, 8, .26)], 160)                                  # bride presque ronde, 8 gros boulons a rondelle
    p = p + disque(bride, 2.76, 3.30, [cercle(0, 0, 2.20, 40)], f, c=.06) + rev([(3.24, 3.0), (3.24, 3.60), (3.29, 3.66), (3.56, 3.66), (3.56, 3.0)], 72, f)
    p = p + couronne(vis12(.33).T(tra(0, 0, .05)) + revolution([(0, .37), (.05, .37), (.05, .1)], 18, "visserie"), 8, 2.76, 3.16, 22.5)
'''),
('''    f = "fonte_grise"
    p = rev([(3.42, 2.6), (3.42, 3.46), (3.56, 3.58), (3.80, 3.62), (4.6, 3.64), (5.6, 3.72), (6.5, 3.90), (7.3, 4.20), (8.0, 4.62), (8.6, 5.14), (9.1, 5.72), (9.5, 6.28), (9.72, 6.52), (9.88, 6.58), (9.90, 7.17), (9.98, 7.25),
             (10.55, 7.25), (10.55, 6.2)], 90, f, seuil=30)
    # nervures entre le fut et la bride arriere
    for t in (18, 57, 123, 162, 200, 238, 302, 340):
        q = bloc([(3.6, 2.8), (3.7, 3.80), (5.6, 4.16), (7.4, 4.98), (8.6, 5.86), (9.4, 6.62), (9.95, 6.98), (9.95, 5.8)], -.12, .12, .045, f, bas=.045)
        p = p + q.T(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]])).T(rot("Z", t))
''','''    f = "fonte_reducteur"
    p = rev([(3.42, 2.6), (3.42, 3.46), (3.56, 3.58), (3.80, 3.62), (4.6, 3.64), (5.2, 3.68), (5.6, 3.72), (6.05, 3.80), (6.5, 3.90), (6.9, 4.03), (7.3, 4.20), (7.65, 4.40), (8.0, 4.62), (8.3, 4.87), (8.6, 5.14), (8.85, 5.42), (9.1, 5.72), (9.3, 6.0), (9.5, 6.28), (9.72, 6.52),
             (9.88, 6.58), (9.90, 7.17), (9.98, 7.25), (10.55, 7.25), (10.55, 6.2)], 120, f, seuil=30)
    # Pas de nervures sur les vues officielles : flancs pleins, presque coniques, et une cuvette en croissant derriere chaque plaque laterale (sphere de rayon 2,85 qui debouche a 2,8 in de l'axe de la plaque).
    e = A_E - p.v[:, 2]; R = np.hypot(p.v[:, 0], p.v[:, 1]); u = p.v[:, :2] / np.maximum(R, 1e-9)[:, None]; corps = (e > 3.9) & (e < 9.87)
    flanc = np.interp(e, [3.8, 4.6, 5.2, 5.6, 6.05, 6.5, 6.9, 7.3, 7.65, 8.0, 8.3, 8.6, 8.85, 9.1, 9.3, 9.5, 9.72], [3.62, 3.66, 3.78, 3.92, 4.15, 4.45, 4.76, 5.08, 5.36, 5.63, 5.85, 6.04, 6.18, 6.30, 6.38, 6.45, 6.53]); N = np.where(corps, R + (np.maximum(flanc, R) - R) * u[:, 0]**2, R)
    for c in (1, -1):
        b = u @ np.array([6.2 * c, .55]); d = b * b - (6.2**2 + .55**2 + (e - 5.95)**2 - 2.85**2); fond = np.where((d > 0) & corps, b - np.sqrt(np.maximum(d, 0)), 99.0); h = np.maximum(.22 - abs(N - fond), 0) / .22; N = np.minimum(N, fond) - h * h * .055
    p.v[:, :2] = u * N[:, None]
'''),
('''    p = couronne(ecrou(.23), 36, 9.90, 6.92, 1.4) + couronne(ecrou(.19, tige_=.02, rondelle=False), 36, 10.93, 7.12, 6.4, "ar")
    return p + couronne(revolution([(0, .12), (.05, .12), (.05, 0)], 10, "fonte_grise"), 9, 9.905, 6.78, 16)
''','''    p = couronne(ecrou(.23), 36, 9.90, 6.92, 1.4) + couronne(ecrou(.19, tige_=.02, rondelle=False), 36, 10.93, 7.12, 6.4, "ar")
    return p + couronne(revolution([(0, .12), (.05, .12), (.05, 0)], 10, "fonte_reducteur"), 9, 9.905, 6.78, 16)
'''),
])
s=io.open(D+'finitions.py',encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
i=s.index('"caoutchouc_noir"'); j=s.index(nl,i); assert s[j-1]==','
s=s[:j]+nl+'    "fonte_reducteur": ((.150, .147, .141), .42, 0, .06, .07, ((.40, .39, .37), .30), .40, "fonderie de magnésium peinte gris foncé"),'+nl+'    "vert_voyant": ((.052, .215, .026), .38, 0, .06, .05, ((.16, .40, .12), .2), .08, "repère vert du voyant"),'+s[j:]
io.open(D+'finitions.py','w',encoding='utf-8',newline='').write(s); print('finitions')
