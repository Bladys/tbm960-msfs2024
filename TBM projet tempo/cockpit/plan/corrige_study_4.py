import os
ICI = os.path.dirname(os.path.abspath(__file__))
def corrige(nom, R):
    p = os.path.join(ICI, nom); s = open(p, encoding="utf-8", newline="").read()
    for a, b in R:
        assert s.count(a) == 1, (nom, s.count(a), a[:90]); s = s.replace(a, b)
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print(nom, len(R), "remplacements")
corrige("faire_plan_cockpit.py", [("\"Chacun coupe sa ligne électrique\"", "\"Chacun coupe sa ligne électrique. 34 éteignent aussitôt leur équipement ; pour les 37 autres, la suite vient avec l'avion « study level »\"")])
corrige("faire_plan_study.py", [("Le simulateur sait couper {N_NATIF} de ces 83 équipements. Les autres, et presque toutes les suites, sont à programmer.</p>", "Le simulateur sait éteindre {N_NATIF} de ces 83 équipements, et le cockpit y ajoutera les {len(ECRANS)} écrans. Le reste, et presque toutes les suites, sont à programmer.</p>"),
    ("ETAPES = [  # titre du bouton", "ECRANS = [\"PFD 1\", \"PFD 2\", \"MFD\", \"TOUCH CTRL 1\", \"TOUCH CTRL 2\", \"STBY INSTR\"]; assert not any(NATIF.get(n) for n in ECRANS) and sum(NATIF.get(n, False) or n in ECRANS for b, n in DJ if b != \"BUS 4\") == 34  # chiffre repris dans le plan du cockpit\nETAPES = [  # titre du bouton")])
