# ================================================================== phare de givre, encastre dans la porte, dirige vers l'arriere et l'aile [M] icelight, hf_pilote
def phare():
    L = []; w, h = PHARE_L; ra = .30; ct = lambda j: X.rect(w + 2 * j, h + 2 * j, ra + j, pas=30)
    p = extrusion(ct(.16), -.115, -.072, trous=[ct(-.03)], fin="phare_fond") + gobelet(ct(-.03), -1.115, -.08, "phare_fond")          # bride sous la peau, parois, fond
    p = p + extrusion(ct(-.022), -.105, -.066, trous=[ct(-.10)], fin="joint_noir")                                                                    # portee du verre
    op = [((.41, .23), .30), ((.74, .58), .30), ((.17, .73), .24)]; di = []                                                                           # trois optiques : centre en fraction de la fenetre vue de dehors (nez a gauche), rayon
    for (fx, fy), r in op:
        cx, cy = -(fx - .5) * w, (fy - .5) * h; T_ = tra(cx, cy, 0)
        p = p + revolution([(-1.105, 0), (-1.105, r * .70), (-.24, r + .035), (-.195, r + .03), (-.215, r), (-.46, r * .72), (-.80, r * .33), (-.83, 0)], 18, "phare_optique", fins=["phare_corps", "phare_corps", "phare_corps", "phare_corps", "phare_optique", "phare_optique", "phare_corps"]).T(T_)
        di.append(revolution([(-.796, 0), (-.80, r * .16), (-.815, r * .27), (-.84, r * .27), (-.84, 0)], 12, "diode_blanche").T(T_))
    for x, y, r in ((.30, .10, .055), (-.02, -.16, .05), (.06, .30, .05), (.42, -.42, .06), (-.44, .48, .05), (.38, .52, .05)): p = p + revolution([(-1.105, 0), (-1.105, r * 1.4), (-.95, r * 1.2), (-.80, r * .9), (-.78, 0)], 6, "phare_corps").T(tra(x, y, 0))
    L.append(dict(p=p.T(M_PH), nom="PP_PHARE", os_=PP, atlas="D", densite=1.4, ouvert=1, eclate=(14, 0, 0), ref="[M] icelight, hf_pilote", libelle="Phare de givre de la porte : boîtier encastré et trois optiques dirigées vers l'aile"))
    L.append(dict(p=X.bloc(ct(-.018), -.062, -.004, .012, "verre_feu", bas=.008).T(M_PH), nom="PP_PHARE_VERRE", os_=PP, atlas="V", densite=1.0, eclate=(18, 0, 0), ref="[M] icelight", libelle="Glace affleurante du phare de givre"))
    L.append(dict(p=somme(di).T(M_PH), nom="PP_PHARE_DIODES", os_=PP, atlas="L", densite=1.0, eclate=(15, 0, 0), ref="[M] icelight", libelle="Diodes du phare de givre"))
    v = T.vis_fraisee(.25, "vis_peinte", n=12); q = [K.de_points((M_PH @ [sx * (w / 2 + .17), sy * (h / 2 + .10), 0, 1])[None, :3])[0] for sx in (-1, 1) for sy in (-1, 1)]
    L.append(dict(p=T.seme(v, [m @ rot("Z", 31.0 * i) for i, m in enumerate(rep_peau(np.array(q)))]), nom="PP_PHARE_VIS", os_=PP, atlas="D", densite=1.3, niv=1, ouvert=1, eclate=(19, 0, 0), ref="[M] icelight", libelle="Quatre vis cruciformes peintes autour du phare de givre"))
    FEUX.append(dict(nom="FEU_GIVRE", genre="givre", p=tuple(PHARE_H), dir=(.75, -.1, -.65), piece="PP_PHARE_DIODES")); return L
