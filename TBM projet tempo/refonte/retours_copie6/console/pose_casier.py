# remplace logement() par un vrai casier ; ajoute la finition « casier »
import re
f="cockpit_d/zones/planche_centre/src/bandeau.py"; s=open(f,encoding="utf-8").read()
a=s.index("FOURREAU = (172.5"); b=s.index("# ------------------------------------------------------------------ HOMESAFE")
neuf='''PENTE_TAB = .020121                                    # la tablette glisse a 5 degres sous l'horizontale : v monte de .020 mm par mm d'enfoncement
FOND_CASIER, RC = -254.5, 6.0                          # fond du casier (n, mm) : la tablette rangee s'arrete a -248,8 ; rayon du raccord entre parois et fond
PLAFOND_CASIER = .14                                   # part perdue par le plafond au fond : la casquette descend derriere (mesuree sur l'avion assemble, 2,5 mm de marge au moins)


def section_casier(I, d):
    """Contour du casier a la profondeur d (mm) : plancher parallele a la course de la tablette, plafond qui descend doucement sous la casquette, joues droites."""
    C = np.array(I, float); v = C[:, 1]; bas = np.clip(-v / 16.0, 0, 1); C[:, 1] = v + PENTE_TAB * d * bas - np.maximum(v, 0) * PLAFOND_CASIER * d / 250.0; return C


def logement(H=0):
    """Casier a droite du bandeau (photos 01c, 05a du 960) : plancher a tapis nervure, deux joues, plafond et fond ferme a 25 cm, tout en noir satine ; raccords arrondis. La tablette y glisse a plat, 5 mm au-dessus du tapis. En mm, plan « bandeau »."""
    p = Fab(); F = "casier"; O = ouverture(H); I = decale(O, -1.4); zr = FOND_CASIER + RC; S = lambda z: section_casier(I, -1.5 - z)
    pr = [(RC * (1 - math.cos(t)), zr - RC * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9 if H else 4)[1:]]; pz = [-1.5, -60.0, -125.0, -190.0, zr]
    A = [en3(O, -1.5)] + [en3(S(z), z) for z in pz] + [en3(decale(S(z), d), z) for d, z in pr]; p.mur(A, ["noir_mat"] + [F] * (len(A) - 2)); p.region([A[-1]], FOND_CASIER, F, 30.0 if H else 40.0, (p.ilot(), 0))
    if H:                                              # tapis nervure du plancher : pas de 6,1 a 6,5 mm lu sur 01c ; relief sous 0,8 mm pour que la cuisson le voie en entier
        yb = float(I[:, 1].min()); t = np.linspace(0, math.pi, 9); z1 = zr - 1.0; f = lambda x, z: np.stack([x + 1.7 * np.cos(t), yb + PENTE_TAB * (-1.5 - z) - .05 + .78 * np.sin(t)], 1)
        for i in range(33): x = 179 + 6.2 * i; p.mur([en3(f(x, z1), z1), en3(f(x, -4.0), -4.0)], F, boucle=False); p.region([f(x, -4.0)], -4.0, F, 0, (p.ilot(), 0))
    return p


'''
s=s[:a]+neuf+s[b:]; open(f,"w",encoding="utf-8",newline="\n").write(s)
f="cockpit_d/zones/planche_centre/src/construit.py"; s=open(f,encoding="utf-8").read(); k='MA.ajoute("carte_sd"'
assert '"casier"' not in s; s=s.replace(k,'MA.ajoute("casier", (50, 51, 54), .45, 0, .06, .05, ((84, 85, 87), .12), .18, ("grain", .28, .006), "interieur du casier, plastique noir satine")\n'+k,1)
open(f,"w",encoding="utf-8",newline="\n").write(s)
