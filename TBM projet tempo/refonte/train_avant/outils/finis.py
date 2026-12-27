# -*- coding: utf-8 -*-
"""Pose les matieres du train dans refonte/avion/src/finitions.py (fichier partage) : seules les lignes des noms ci-dessous changent, une neuve se range apres la derniere ligne du train.
Remplace ou s'arrete : relit le fichier, chaque nom y est exactement une fois, ecrit a cote, compile, compare le reste du fichier, puis os.replace.   python finis.py <dossier src>"""
import sys, os, re, py_compile, importlib.util
F = os.path.join(sys.argv[1], "finitions.py")
N = '''
"train_blanc": ((.735, .725, .690), .33, 0, .02, .05, ((.46, .455, .43), .22), .05, "alliage d'aluminium, peinture blanc crème satinée"),
"blanc_creme": ((.760, .728, .672), .36, 0, .02, .05, ((.52, .50, .47), .20), .05, "peinture blanc crème"),
"nez_laque": ((.690, .690, .660), .30, 0, .03, .05, ((.50, .50, .48), .20), .06, "stratifié peint en blanc satiné"),
"jante_argent": ((.390, .382, .358), .42, 0, .04, .06, ((.56, .555, .54), .25), .06, "magnésium, peinture argent satinée"),
"jante_levre": ((.455, .450, .430), .38, 0, .04, .06, ((.62, .615, .60), .25), .03, "lèvre de la jante, peinture argent lustrée"),
"jante_creux": ((.262, .257, .241), .48, 0, .06, .07, ((.30, .295, .28), .20), .10, "creux de la jante, peinture argent ternie"),
"jante_fond": ((.112, .109, .101), .58, 0, .06, .06, ((.13, .127, .12), .15), .05, "fond des gorges de la jante"),
"jante_lettres": ((.480, .473, .450), .40, 0, .04, .06, ((.60, .595, .58), .20), .03, "lettres coulées, dessus lustré"),
"pneu": ((.0195, .0194, .0188), .72, 0, .10, .05, ((.036, .035, .034), .15), .05, "caoutchouc"),
"pneu_use": ((.0340, .0334, .0318), .80, 0, .12, .06, ((.050, .049, .046), .15), .05, "bande de roulement"),
"silicone_orange": ((.420, .0230, .0125), .55, 0, .06, .05, ((.50, .080, .045), .10), .06, "joint tubulaire en silicone"),
"cadmium_clair": ((.560, .430, .215), .38, .85, .06, .06, ((.66, .56, .36), .20), .04, "acier cadmié, couleur laiton"),
"joint_fond": ((.0140, .0140, .0142), .66, 0, .08, .05, ((.040, .040, .040), .10), .05, "fond du joint des trappes, noir mat"),
"soute_gris": ((.205, .210, .215), .40, 0, .04, .05, ((.42, .42, .42), .20), .06, "tôle peinte en gris"),
"soute_kaki": ((.330, .262, .180), .44, 0, .04, .05, ((.50, .47, .38), .18), .07, "tôle du puits, peinture kaki"),
"soute_blanc": ((.700, .695, .660), .34, 0, .02, .05, ((.50, .50, .48), .20), .06, "tôle peinte en blanc satiné"),
"ventre_noir": ((.0085, .0085, .0090), .11, 0, .03, .02, ((.10, .10, .10), 0), 0, "peau du ventre, peinte par la livrée"),
"phare_platine": ((.300, .300, .322), .42, 0, .03, .05, ((.40, .40, .41), .12), .04, "platine gris moyen du phare"),
"phare_optique": ((.330, .345, .375), .10, 0, .01, .02, ((.60, .62, .64), .10), 0, "optique en verre moulé, gris bleu clair"),
"phare_filet": ((.780, .800, .825), .08, 0, .01, .02, ((.80, .82, .84), .10), 0, "arêtes claires des optiques"),
"phare_facette": ((.052, .056, .074), .10, 0, .01, .02, ((.40, .42, .45), .10), 0, "creux des cannelures des optiques, reflets sombres"),
"phare_fond": ((.0240, .0245, .0260), .45, 0, .04, .04, ((.05, .05, .05), .10), .03, "monture noire des optiques"),
"phare_puits": ((.095, .092, .100), .38, 0, .03, .04, ((.16, .16, .17), .10), .03, "puits des vis de la platine, gris sombre"),
"phare_lettres": ((.440, .440, .455), .42, 0, .02, .04, ((.5, .5, .51), .10), .02, "logo clair du phare"),
'''
L = [l for l in N.strip().split("\n")]; noms = [re.match(r'"(\w+)": ', l).group(1) for l in L]; assert len(set(noms)) == len(noms)
s = open(F, encoding="utf-8", newline="").read(); fdl = "\r\n" if "\r\n" in s else "\n"; T = s.split(fdl); ANCRE = [i for i, l in enumerate(T) if l.startswith('    "caoutchouc_noir": (')]; assert len(ANCRE) == 1; ajout = []
for n, l in zip(noms, L):
    k = [i for i, x in enumerate(T) if x.startswith('    "%s": (' % n)]; assert len(k) <= 1, (n, k)
    if k: T[k[0]] = "    " + l
    else: ajout.append("    " + l)
T[ANCRE[0] + 1:ANCRE[0] + 1] = ajout; t = fdl.join(T); g = F + ".train_avant"; open(g, "w", encoding="utf-8", newline="").write(t); py_compile.compile(g, cfile=g + "c", doraise=True); os.remove(g + "c")
def lit(f): sp = importlib.util.spec_from_loader("x", loader=None); m = importlib.util.module_from_spec(sp); exec(compile(open(f, encoding="utf-8").read(), f, "exec"), m.__dict__); return m.F
A, B = lit(F), lit(g); autres = [k for k in A if k not in noms and A[k] != B.get(k)]; assert not autres and set(B) - set(A) <= set(noms), autres
assert open(F, encoding="utf-8", newline="").read() == s, "le fichier a change pendant le travail : recommencer"
os.replace(g, F); print("%d lignes changees, %d neuves : %s" % (len(noms) - len(ajout), len(ajout), [a.split('"')[1] for a in ajout]))
