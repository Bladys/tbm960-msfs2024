import re
t = open("ordres_poste.txt", encoding="utf-8").read()
for ev, var, n in (("TAXI_LIGHTS_SET", "LIGHT TAXI", 7), ("LANDING_LIGHTS_SET", "LIGHT LANDING", 8), ("NAV_LIGHTS_SET", "LIGHT NAV", 12), ("STROBES_SET", "LIGHT STROBE", 13), ("RECOGNITION_LIGHTS_SET", "LIGHT RECOGNITION", 11), ("LOGO_LIGHTS_SET", "LIGHT LOGO", 10)):
    a = len(re.findall(r"\| *%s *\| *[01] *\| *%d *\| *%s:%d;" % (ev, n, var, n), t)); assert a == 2, (ev, a)
    t = re.sub(r"(\| *%s *\| *[01] *\| *)%d( *\| *%s:)%d;" % (ev, n, var, n), r"\g<1>1\g<2>1;", t)
L = []
for l in t.splitlines():
    if l.startswith("Generatrice : ne produit plus"): l = "Generatrice coupee : ne debite plus | - | 0 | 0 | ELECTRICAL GENERATOR AMPS:1;amperes | 0 | .05 | 3"
    if l.startswith("Generatrice : produit"): l = "Generatrice remise : debite | - | 0 | 0 | ELECTRICAL GENERATOR AMPS:1;amperes | 4 | 3.5 | 3"
    if l.startswith("Demarrage : pompe en marche"): L += ["Avant demarrage : allumage AUTO, bougies au repos | - | 0 | 0 | TURB ENG IS IGNITING:1;Bool | 0 | .1 | 1", "Avant demarrage : generatrice, tension | - | 0 | 0 | ELECTRICAL GENERATOR ACTIVE:1;Bool | 0 | .1 | 1"]
    L.append(l)
    if l.startswith("Demarrage : demarreur |"): L.append("Demarrage : les bougies s'allument avec le demarreur | - | 0 | 0 | TURB ENG IS IGNITING:1;Bool | 1 | .1 | 2")
L.append("Moteur en marche : bougies au repos | - | 0 | 0 | TURB ENG IS IGNITING:1;Bool | 0 | .1 | 2")
open("ordres_poste.txt", "w", encoding="utf-8").write("\n".join(L) + "\n"); print(len(L), "lignes")
