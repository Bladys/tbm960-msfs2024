S=open("conduit_nouveau.py",encoding="utf-8").read()
def r(a,b,n=1):
    global S
    assert S.count(a)==n,(S.count(a),a[:90]); S=S.replace(a,b)
i=S.index("def piece_de(o):"); j=S.index("def conduit_admission():")
S=S[:i]+'''def de_objet(o):
    """Relit un objet booleen comme une Piece (repere H, pouces), avec ses UV et ses finitions, puis le retire de la scene."""
    me = o.data; uv = me.uv_layers.active.data; p = Piece(); M = np.linalg.inv(np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER); X = np.array([v.co[:] for v in me.vertices])
    p.ajoute((np.c_[X, np.ones(len(X))] @ M.T)[:, :3], [tuple(q.vertices) for q in me.polygons], [[tuple(uv[k].uv) for k in q.loop_indices] for q in me.polygons], [me.materials[q.material_index].name for q in me.polygons]); jette(o); return p


'''+S[j:]
r('i = objet(gaine_conduit(0, g, sc - .3, S_BAC[1] - .12), "dedans", **KW)','i = objet(gaine_conduit(0, f, sc - .3, S_BAC[1] - .12), "dedans", **KW)')
r('return repere(np.array(ps(0, plancher(s), s)) + u * t + n * h, n, (1, 0, 0)) @ np.diag([1, 1, 1, 1.0])','return repere(np.array(ps(0, plancher(s), s)) + u * t + n * h, n, (1, 0, 0))')
i=S.index("    A = lambda s, d: [(x, y_, A_S - s) for"); j=S.index("    return o, p\n",i)
S=S[:i]+'''    A = lambda s, d: [(x, y_, A_S - s) for x, y_ in _anneau_conduit(s, d)[1:30]]
    p = p + tole([A(41.72, .125), A(41.75, .20), A(42.27, .20), A(42.30, .125)], [A(s, .095) for s in (41.72, 41.75, 42.27, 42.30)], f)
'''+S[j:]
r('''    """Conduit d'air sous le moteur, de la couronne jusqu'au plenum : son plancher remonte devant le puits du train avant et son toit epouse le moteur. Rend le conduit et ses brides."""
''','''    """Conduit d'air sous le moteur, de la couronne jusqu'au plenum : son plancher remonte devant le puits du train avant et son toit epouse le moteur. Rend le conduit et ses brides."""
    from pieces_capot import tole
''')
r('sc = K.S_COL + .09; n = 64\n','sc = K.S_COL + .09\n')
r('gaine_conduit(.11, f, K.S_COL + .09, S_BAC[1])','gaine_conduit(.095, f, K.S_COL + .09, S_BAC[1])')
r("+ _embase(P[0] + np.array([c * .02, 0, 0]), (c, 0, 0), R_SORTIE + .02, f)","+ _embase(np.array([c * (_forme_conduit(37.9)[0] + .195), *P[0][1:]]), (c, 0, 0), R_SORTIE + .02, f)")
r('''    a, t = au_long(P, 17.0); q = collier(a, t, R_SORTIE + .02, (0, 1, 0), "gaine_noire", l=.7, lp=.6, ep=.12); p = p + q + boite(''','''    a, t = au_long(P, float(np.interp(55.6, A_S - P[:, 2], L))); q = collier(a, t, R_SORTIE + .02, (0, 1, 0), "gaine_noire", l=.7, lp=.6, ep=.12); p = p + q + boite(''')
r('a, t = au_long(P, 18.5); p = p + collier(','a, t = au_long(P, float(np.interp(58.2, A_S - P[:, 2], longueur(P)))); p = p + collier(')
open("conduit_nouveau.py","w",encoding="utf-8",newline="\n").write(S)
