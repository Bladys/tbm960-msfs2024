"""Prepare LIGNES pour pieces_alentour.py (mes lignes dans durites_avant et durites_arriere) a partir du texte de depart exact."""
W = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cables_moteur/"; t = open(W + "avant/pieces_alentour.py", encoding="utf-8").read().replace("\r\n", "\n")
def bout(a, b, apres=False):
    i = t.index(a); assert t.count(a) == 1, a; j = t.index(b, i); return t[i:j + len(b)] if apres else t[i:j]
L = []
v = bout("    # grosse tresse verte : arceau, te, bras superieur gauche, cloison", "    return r_, g, h, n_"); L.append((v, "    q, u = tresses_avant(); h = h + q; n_ = n_ + u                                                                               # faisceaux electriques du flanc gauche\n"))
v = bout("    # cable noir couche dans le creux des deux gaines, cote exterieur [F]", "    lien_commun([(A, r, V(20.80, 5.60, 66.53))"); L.append((v, "    C, q, u = cable_des_gaines(A, B, r); h = h + q; n_ = n_ + u                                                                  # cable de charge, dans le creux des deux gaines\n"))
v = bout("; a, b = np.asarray(X[-1], float), np.asarray(X[-2], float); h = h + balaye(allege(souple([a + (b - a) * .15] + suite", '10, "gaine_noire")', True); L.append((v, ""))
v = bout("    # tresses vertes entre les gaines, manchon gris froisse et sa cosse", "    lien(X, V(16.93, 10.99, 67.6), .13, (.6, .8, 0)); lien(A,"); L.append((v + "    lien(X, V(16.93, 10.99, 67.6), .13, (.6, .8, 0)); lien(A,", "    q, u = tresses_arriere((H1, H2, H3, H5), A, r); h = h + q; n_ = n_ + u                                                       # cables du demarreur, petites tresses, cables du boitier dore\n    lien(A,"))
for v, w in L: assert t.count(v) == 1; print(len(v), "->", len(w), "|", v[:70].strip(), "...", v[-60:].strip().replace("\n", " / "))
open(W + "travail/neuf_alentour_9.py", "w", encoding="utf-8", newline="\n").write("LIGNES = [\n" + "".join("    (%r,\n     %r),\n" % q for q in L) + "]\n")
