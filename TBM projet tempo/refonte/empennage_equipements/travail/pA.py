# @apres unit
# ================================================================== bandes et pastilles : joints, vis et rivets (planches TBM960_TOLE, lettres H et N, et TBM960_COUTURES, lettre U)
import rubans as RB
# @apres unit
TETE_MM = dict(vis_doree=6.5, vis_inox=6.5, vis_peinte_4=4.5, vis_peinte_8=8.5)      # diamètre de la tête dessinée sur la planche
# @apres unit
def decal(*ps):
    """réunit des décalcomanies : chaque face garde le sens que la pose lui a donné."""
    q = somme(ps); q.sens = True; return q
# @apres unit
def miroir(p): return decal(p.T(np.diag([-1.0, 1, 1, 1])))
# @apres unit
def filet(PN, bande="joint_tole", k=1.0, ferme=False, leve=.006):
    """bande de tôlerie le long de la ligne PN = (points, normales) ; k agrandit ou affine le motif, en long comme en travers."""
    P, N = (np.asarray(q, float) for q in PN); q = RB.ruban(P / k, N, bande, ferme=ferme, leve=leve / k); q.v = q.v * k; return decal(q)
# @apres unit
def tetes(PN, bande="vis_doree", d=None, leve=.004, tour=0.0):
    """têtes de vis en décalcomanies, deux triangles pièce, aux points PN = (points, normales) ; d : diamètre de la tête, en pouces (celui de la planche par défaut). Comme sur l'avion, deux empreintes voisines n'ont pas la même orientation."""
    P, N = (np.atleast_2d(np.asarray(q, float)) for q in PN); N = unit(np.broadcast_to(N, P.shape)); b = RB.B[bande]; k = 1.0 if d is None else d * 25.4 / TETE_MM[bande]; c = .5 * b["haut_mm"] / 25.4 * k; du = .5 * b["haut_mm"] / b["tuile_mm"]; V, Fa, UV = [], [], []
    for i, (p, n) in enumerate(zip(P, N)):
        x = np.array([0, 0, 1.0]) if abs(n[2]) < .9 else np.array([1.0, 0, 0]); x = unit(x - (x @ n) * n); y = np.cross(n, x); t = math.radians(tour + i * 137.5); x, y = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t); u = (i % b["motifs"] + .5) / b["motifs"]; o = len(V); q = p + leve * n
        V += [q - (x + y) * c, q + (x - y) * c, q + (x + y) * c, q - (x - y) * c]; Fa.append((o, o + 1, o + 2, o + 3)); UV.append([(u - du, b["v0"]), (u + du, b["v0"]), (u + du, b["v1"]), (u - du, b["v1"])])
    return decal(Piece().ajoute(np.array(V), Fa, UV, RB.FIN.get(b.get("lettre")) or "couture"))
# @apres unit
def rondes(PN, d=.60, tete=.36, bande="vis_doree"):
    """vis à tête fraisée dans sa rondelle cuvette claire : la rondelle est une tête d'inox agrandie, dont la tête posée dessus cache l'empreinte [P N14NX]."""
    return decal(tetes(PN, "vis_inox", d, .004), tetes(PN, bande, tete, .0085, 20.0))
# @apres unit
def sur_coque(th, a): return coque(th, a), nor_coque(th, a)
# @apres unit
def sur_toit(x, a): P = S.toit(x, a); return P, unit(S.toit(x, a, 1.0) - P)
# @apres unit
def sur_ventre(x, a): P = S.ventre(x, a); return P, unit(S.ventre(x, a, 1.0) - P)
# @apres unit
def flanc_d(y, a, cote=1, d=0.0): return sur_derive(y, a, d, cote), nor_derive(*np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)), cote)
# @apres unit
def face_p(x, a, c, d=0.0): return sur_plan(x, a, c, d), nor_plan(*np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)), c)
