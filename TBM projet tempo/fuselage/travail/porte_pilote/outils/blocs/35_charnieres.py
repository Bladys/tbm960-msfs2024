# ================================================================== charnieres : deux bras en col de cygne
def _arc(r, a0, a1, n): t = np.linspace(a0, a1, n) * RAD; return [(r * math.cos(v), r * math.sin(v)) for v in t]


def unis(O):
    """reunit des objets Blender (toles) dans le premier"""
    import bpy
    for q in O:
        if not q.users_collection: bpy.context.scene.collection.objects.link(q)
    with bpy.context.temp_override(active_object=O[0], object=O[0], selected_objects=O, selected_editable_objects=O): bpy.ops.object.join()
    return O[0]


def charnieres():
    """Plan (p, z) d'une charniere : p vers l'arriere, z dehors, l'axe en (0, 0). Bras verifie en rotation par travail/porte_pilote/outils/bras2d.py : il sort de sa poche sans toucher la peau.
    Le bras passe au-dessus de la bande de tole qui separe la poche de la baie, redescend dans la fente de la porte, et s'ancre dans le caisson."""
    br, po, tr = Piece(), Piece(), []; L = []; plaques = []
    for nom, p0, corps, ens, lang in (("HAUTE", -.90, _arc(.40, 95, 262, 9) + [(.28, -.33), (.62, -.23), (1.16, -.03), (1.18, .01), (1.18, .43)], (.66, -.16, 20.0), 1.515), ("BASSE", -1.36, [(-.56, .715), (-.56, .50)] + _arc(.40, 165, 262, 7) + [(.28, -.32), (.62, -.13), (1.03, .23), (1.05, .28), (1.05, .715)], (.60, -.06, 41.0), 1.406)):
        M = charn(nom); z0 = z_peau(M, .6, 0.0); k = (z_peau(M, .6, .5) - z_peau(M, .6, -.5)); B = np.eye(4); B[:3, 0], B[:3, 1], B[:3, 2], B[:3, 3] = M[:3, 0], M[:3, 2], -(M[:3, 1] + k * M[:3, 2]), M[:3, 3] + (z0 - (.469 if nom == "HAUTE" else .753)) * M[:3, 2]; zs = .469 if nom == "HAUTE" else .753
        br = br + X.bloc(corps[::-1], -.49, .49, .05, "peinture_noire", bas=.05).T(B)                                    # corps
        nz = [(r * math.cos(v * RAD), r * math.sin(v * RAD)) for v, r in ((111, .545), (117, .556), (128, .535), (142, .515), (158, .503), (177, .50), (197, .50))] if nom == "HAUTE" else [(-.68, .789), (-.7245, .781)] + [(-.72 + .247 * math.cos(v * RAD), .535 + .247 * math.sin(v * RAD)) for v in (108, 126, 144, 162, 180)] + [(-.952, .39)]
        tg = np.gradient(np.array(nz), axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); br = br + X.lisse(extrusion(nz + [tuple(q + .03 * np.array([-v[1], v[0]])) for q, v in zip(np.array(nz), tg)][::-1], -.465, .465, fin="fuselage_ext"), 50).T(B)          # bout arrondi, peint comme l'avion, qui plonge dans la poche [M] n330kt (kt_pilote)
        c, zf, an = ens; I = B @ tra(c, zf, 0) @ rot("Z", an) @ rot("X", 90); br = br + X.bloc(X.rect(1.02, .94, .10), -.02, .085, .02, "peinture_noire", trous=[stade(.70, .42, n=8)]).T(I)       # face interieure evidee
        g, d = lang, zs; ha = (lambda z: math.sqrt((g + .008) ** 2 + d ** 2 - z * z) if (g + .008) ** 2 + d ** 2 > z * z else g)              # face avant de la languette : a la distance de l'arete de tole ou rien ne touche
        pr = [(1.10, d + .014), (1.10, d + .030), (g + .063, d + .030), (g + .063, d - .064), (g + .44, d - .064), (g + .44, d - .34), (ha(d - .34) + .004, d - .34), (ha(d - .18), d - .18), (ha(d - .06), d - .06), (g + .008, d + .014)]; br = br + extrusion(pr, -.47, .47, fin="peinture_noire").T(B)
        # plaque peinte affleurante : elle ferme la poche, sauf un vide noir a l'avant
        x0 = -.25 if nom == "HAUTE" else -.72; Q = X.rect(1.50 - x0 - (.10 if nom == "BASSE" else 0), .97, .10, cx=(x0 + 1.50 - (.10 if nom == "BASSE" else 0)) / 2); q = np.array([(M @ [x, y, z_peau(M, .6, 0) + k * y, 1])[:3] for x, y in Q]); plaques.append((nom, K.de_points(q)))
        # poche : fond et cotes, ouverte vers la baie par l'entaille de la paroi
        f = [(p0 - .04, d - .058), (p0 - .04, -.30), (-.70, -.55), (.35, -.55), (1.05, d - .75), (g + .02, d - .705)] if nom == "HAUTE" else [(p0 - .04, d - .058), (p0 - .04, -.80), (-1.0, -1.22), (.17, -1.22), (.47, -.62), (1.0, d - .75), (g + .02, d - .705)]
        f = np.array(f); ce = np.array([.1, .1])

        def hors(k):                                                                 # la ligne du fond, repoussee de k vers le dehors de la poche
            r = []
            for i in range(len(f)):
                v = _n(f[min(i + 1, len(f) - 1)] - f[max(i - 1, 0)]); q = f[i] + k * np.array([v[1], -v[0]]); r.append(q if np.linalg.norm(q - ce) > np.linalg.norm(f[i] - ce) else 2 * f[i] - q)
            r = np.array(r); r[0, 1] = f[0, 1]; return r
        po = po + extrusion(list(map(tuple, f)) + list(map(tuple, hors(.06)[::-1])), -.585, .585, fin="noir_mat").T(B); h = hors(.03); h[0, 1] = d - .062
        for z in (-.62, .55): po = po + extrusion([tuple(v) for v in h] + [(h[-1][0], d - .062)], z, z + .07, fin="noir_mat").T(B)
        po = po + tige(-.56, .56, .15, 16, "acier_poli", .03).T(B)
        sg = 1 if nom == "HAUTE" else -1; S_ = []                                              # bossage de l'axe : son logement bombe la tole, au-dessus du bras du haut, au-dessous du bras du bas [M] n330kt (kt_pilote)
        for y, k_ in ((.61, 1), (1.52, 1), (1.62, .85), (1.70, .55), (1.745, .15)):
            R_ = .469 + .058 * k_; b_ = math.sqrt(R_ * R_ - .469 ** 2); S_.append([(M @ [x, sg * y, z_peau(M, x, sg * y) + e, 1])[:3] for x, e in [(b_ * u, math.sqrt(R_ * R_ - (b_ * u) ** 2) - .469 + .002) for u in (-1, -.55, 0, .55, 1)] + [(b_, -.02), (-b_, -.02)]])
        po = po + X.lisse(coque(np.array(S_)[::sg], "fuselage_ext"), 50)
        tr += [(a, y) for y, a in TR.CHARNIERES[nom][3]]
    v = T.vis_fraisee(.31, "visserie", n=12); po2 = T.seme(v, [m @ rot("Z", 23.0 * i) for i, m in enumerate(rep_peau(ay(tr)))])
    L.append(dict(p=br, nom="PP_BRAS", os_=PP, atlas="D", densite=1.1, eclate=(10, 0, 6), ref="[M] [P]", libelle="Bras de charnière en col de cygne, noirs, face intérieure évidée"))
    o = [T.tole("PP_BRAS_PLAQUE_" + nom, K, q, d0=.012, d1=.045, maille=(1.2, 2.0), biseau=.015, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="fuselage_ext", bord=(1.0, 1.6)) for nom, q in plaques]
    L.append(dict(p=unis(o), nom="PP_BRAS_PLAQUES", os_=PP, atlas="D", densite=1.3, eclate=(16, 0, 6), ref="[M] hf_pilote", libelle="Plaques peintes des deux bras de charnière, qui ferment leurs poches"))
    L.append(dict(p=po, nom="PP_POCHES", os_=FU, atlas="D", densite=.8, eclate=(-4, 0, 6), ref="[E] [M]", libelle="Poches des charnières sous la peau, avec leur axe"))
    L.append(dict(p=po2, nom="PP_POCHES_VIS", os_=FU, atlas="D", densite=1.3, niv=1, ouvert=1, eclate=(14, 0, 8), ref="[M] hf_pilote", libelle="Huit vis cruciformes des ferrures de charnière"))
    return L
