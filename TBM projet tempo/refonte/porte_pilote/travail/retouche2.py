S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"
f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
# alcove fermee : fond plat, plaque polie posee dessus
r("lv - y, .42), .02), x - 24.60, .15); return np.minimum(g, c)","lv - y, .42), .02), x - X_ALCOVE, .10); return np.minimum(g, c)")
r("def f_marche(P):",'X_ALCOVE = 24.10                                                                     # fond plat de l\'alcove du marchepied : il reste .18 in de garniture derriere lui, elle est fermee de partout\n\n\ndef f_marche(P):')
i=t.index("def plaque_pied():"); j=t.index("COUTURE = [(-140.2"); t=t[:i]+'''def plaque_pied():
    """plaque argentee au fond de l'alcove ou se range le marchepied : tole plate polie a coins ronds, posee a plat, quatre vis [P] ref_t980_bas (N330KT) [O] fait 79"""
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 0, 1.0), (0, 1.0, 0), (-1.0, 0, 0), (X_ALCOVE, -1.50, -122.12)          # X vers le nez, Y vers le haut, Z vers la cabine
    p = X.bloc(X.rect(5.30, 3.30, .32, pas=18), -.03, .062, .022, "alu_poli_ext") + T.seme(vis_(d=.27, fin="visserie", empreinte="croix", h=.010, prof=.045, n=12), [tra(x, y, .062) @ rot("Z", 25 + 40 * x) for x in (-2.30, 2.30) for y in (-1.30, 1.30)])
    return dict(p=garde_sens(X.lisse(p, 40)).T(M), nom="PP_PLAQUE_PIED", os_=PP, atlas="P", densite=1.3, eclate=(-14, -2, 0), ref="[P] ref_t980_bas [O] figure du manuel", libelle="Plaque argentée au fond de l'alcôve où se range le marchepied : tôle plate polie, quatre vis")


'''+t[j:]
open(f,"w",encoding="utf-8",newline="\n").write(t)
