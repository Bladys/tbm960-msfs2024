import os, re
FD = os.environ["FDW"]
f = FD + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
rempl("i = stations(PEAU.point(C1, H), .010, 1.6)", "i = stations(PEAU.point(C1, H), .013, 1.8)")
rempl("r = .054; A = 2 * PI * np.arange(5) / 5", "r = .062; A = 2 * PI * np.arange(5) / 5")
rempl("[(-(rw - ri) / 2, -.05), ((rw - ri) / 2, -.05), ((rw - ri) / 2 - .008, .014), (-(rw - ri) / 2 + .02, .018)]", "[((rw - ri) / 2, -.05), ((rw - ri) / 2 - .008, .014), (-(rw - ri) / 2 + .02, .018)]")
rempl("(-.24, rb + .02), (-1.05, rb - .02), (-1.05, rb - .20)], 20,", "(-.24, rb + .02), (-1.05, rb - .02)], 18,")
rempl('fin="alu_brosse", maille=(1.2, .8))\n    prise', 'fin="alu_brosse", maille=(2.4, .8))\n    prise')
# plaquette du carburant : pièce mince posée sur la peau, qui porte le texte
rempl("""def plaque_terre():
""", """PLAQ = (208.65, -149.1, 5.5, 2.10)                                              # plaquette du carburant [O] manuel ; place [M] : juste vers le bout d'aile


def plaquette():
    x, a, l, h = PLAQ; D = Decale(x, a, "h")
    return [dict(p=semelle("EQ_PLACARD", D, F.rect(h, l, .16), d0=-.03, d1=.009, fin="autocollant_blanc", biseau=.004, maille=(1.1, 2.8)), nom="EQ_PLACARD", libelle="Plaquette du carburant, autocollante", ref="[O] manuel, dessin 8", eclate=(0, 4, 0), atlas="Y", densite=.6)]


def plaque_terre():
""")
rempl("bouchon() + plaque_terre()", "bouchon() + plaquette() + plaque_terre()")
a = s.index("    # bandes de moins de 1,1 in de corde"); b = s.index('    o, n = _sur(bx, ba, "h"); o = tuple(np.array(o) + .12')
s = s[:a] + """    e("eq_jet_arriere", bx, ba - 3.60, "h", (1, 0, 0), 3.6, .86, "Marquage « JET FUEL ONLY » autour du bouchon", "[O] dessin du manuel, redessiné"); e("eq_jet_avant", bx, ba + 3.60, "h", (1, 0, 0), 3.6, .86, "Marquage « JET A1 - JP4 » autour du bouchon", "[O] dessin du manuel, redessiné")
    for k, da in ((1, -1), (2, 1)):      # texte de la plaquette en deux bandes de 1,06 in : chacune est plane à .002 in près et tient en un carreau (« _1 » vers l'arrière)
        o, n = _sur(PLAQ[0], PLAQ[1] + da * .52, "h"); L.append(dict(nom="eq_placard_carburant_%d" % k, sur="EQ_PLACARD", o=tuple(np.array(o) + .009 * np.array(n)), n=n, x=(1, 0, 0), l=PLAQ[2], h=1.06, libelle="Plaquette du carburant : type, capacité, additif, bande %d" % k, ref="[O] manuel, redessinée"))
""" + s[b:]
open(f, "w", encoding="utf8").write(s)
f = FD + "/dessins_aile_equipement.py"; s = open(f, encoding="utf8").read()
rempl('i = toile(5.6, 1.5); arc(i, i.width / 2, i.height / 2 + 3.42 * U, 3.78 * U, "JET FUEL ONLY", .40, NOIR); bandes(i, dossier, "eq_jet_arriere", NOIR, .76)', 'i = toile(3.6, .86); arc(i, i.width / 2, i.height / 2 + 3.60 * U, 3.78 * U, "JET FUEL ONLY", .40, NOIR); fini(i, dossier, "eq_jet_arriere", NOIR)')
rempl('i = toile(5.6, 1.5); arc(i, i.width / 2, i.height / 2 - 3.42 * U, 3.78 * U, "JET A1 - JP4", .40, NOIR, dessus=False); bandes(i, dossier, "eq_jet_avant", NOIR, .76)', 'i = toile(3.6, .86); arc(i, i.width / 2, i.height / 2 - 3.60 * U, 3.78 * U, "JET A1 - JP4", .40, NOIR, dessus=False); fini(i, dossier, "eq_jet_avant", NOIR)')
open(f, "w", encoding="utf8").write(s)
