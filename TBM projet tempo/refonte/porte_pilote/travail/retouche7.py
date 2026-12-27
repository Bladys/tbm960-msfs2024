S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r("return (D - r[2]) / m, (r[3] - r[14]) * .85, (r[2] - D) / m - EP_LEVRE","return (D - r[2]) / m, (r[3] - r[14] + .10) * .85, (r[2] - D) / m - EP_LEVRE          # le dernier bord, .10 in, est la baguette exacte de bord_levre")
r("np.maximum(np.maximum(c2(A, B_, .045), C_), -1.35 - r[3, k])","np.maximum(np.maximum(np.maximum(A, B_), C_), -1.35 - r[3, k])")
r("lambda P: levre_(REL(P))[1], .045), (lambda","lambda P: levre_(REL(P))[1], 0), (lambda")
r("PM_H, PM_C, PM_Q = .30, .17, (1.95, 2.20, 1.05)","PM_H, PM_C, PM_Q = .24, .13, (1.95, 2.75, 1.75)")
r("sur = (np.abs(paroi(r)) < .02) & (np.abs(bosse_pm(V, r)) < 1e-4);","bo = np.abs(bosse_pm(V, r)); sur = np.abs(paroi(r)) < .06;")
r("z = z * (r[2] < r[12] - .02)[sur]; f = np.abs(paroi(REL(V[F_].mean(1)))) < .08","z = z * (r[2] < r[12] - .02)[sur] * (1 - lisse_(bo[sur], 0, .05)); f = np.abs(paroi(REL(V[F_].mean(1)))) < .14")
r("np.where(conge_paroi(P), .925, 1.0))","np.where(np.abs(bosse_pm(P, REL(P))) > .01, .85, np.where(conge_paroi(P), .925, 1.0)))")
r("tri=(4380, 4430, 1800)","tri=(4560, 4330, 1800)")
r("(zb + .012, .90), (zb + .090, .845), (zb + .148, .785), (zb + .164, .725), (zb + .135, .655), (zb + .05, .605)","(zb + .012, .87), (zb + .055, .825), (zb + .085, .770), (zb + .092, .715), (zb + .078, .655), (zb + .03, .605)")
r("def bords_embrasure():",'''def bord_levre():
    """baguette du bout de la levre, le long du montant de la coque : ligne exacte a 2,5 mm de l'arete, bout arrondi, 3,5 mm d'epaisseur ; elle recouvre le bout du volume moule, que la reduction ferait onduler"""
    S_ = np.r_[72.9, 73.4, 74.0, 74.7, 75.5, np.arange(76.6, 90.5, 1.55), 91.0, 91.6, 92.2, 92.8, 93.4, 94.0, 94.6, 95.2]; q, w, _ = au(S_); n = len(S_); r = REL(K.point(q + .25 * w, -2.8)); le = r[14]; G = []

    def face(e):
        d = np.full(n, -2.8)
        for _ in range(6): R = REL(K.point(q + e[:, None] * w, d)); R[3] = e; d = face_c(R)[0]
        return d
    for x, h in ((-.23, -.022), (-.18, .003), (-.06, .003), (-.014, -.010), (0, -.040), (0, -.105), (-.02, -EP_LEVRE - .003), (-.18, -EP_LEVRE - .003), (-.23, -EP_LEVRE + .022)):
        e = le + x; d, d2 = face(e), face(e - .04); p = (d - d2) / .04; m = np.sqrt(1 + p * p); G.append(K.point(q + (e + h * p / m)[:, None] * w, d - h / m))
    return coque(np.stack(G, 1), "garniture_claire")


def bords_embrasure():''')
r('return dict(p=garde_sens(X.lisse(p, 55)), nom="PP_BORDS_EMBRASURE"','p = p + bord_levre(); return dict(p=garde_sens(X.lisse(p, 55)), nom="PP_BORDS_EMBRASURE"')
r("Bord de l'embrasure de la glace, fente","Bord de la lèvre le long du montant, bord de l'embrasure de la glace, fente")
open(f,"w",encoding="utf-8",newline="\n").write(t)
