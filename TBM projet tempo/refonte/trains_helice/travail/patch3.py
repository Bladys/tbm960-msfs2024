p = "vus.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
r('sans = lambda S: [s for s in net(S) if s["noeud"] not in ("ROUE_FLOUE",)]', '''COMP = ("ENTOURAGE", "MOTEUR_ARRIERE", "MOTEUR_AVANT", "MOTEUR_FAISCEAUX", "MOTEUR_GENERATEUR", "BOUCHON", "TAMIS")
        def sans(S, etat="ferme"): x = dict(ferme=COMP, ouvert=("MOTEUR_PUITS",), rentre=COMP + ("MOTEUR_PUITS",))[etat]; return [s for s in net(S) if s["noeud"] != "ROUE_FLOUE" and not s["noeud"].startswith(x)]''')
r('sans(charge(base, dict(TRAIN=dict(TRAIN_AVANT=0.))))', 'sans(charge(base, dict(TRAIN=dict(TRAIN_AVANT=0.))), "rentre")')
r('sans(charge(base, dict(CAPOT=dict(CAPOT_PORTE_G=3.33, CAPOT_PORTE_D=3.33))))', 'sans(charge(base, dict(CAPOT=dict(CAPOT_PORTE_G=3.33, CAPOT_PORTE_D=3.33))), "ouvert")')
open(p, "w", encoding="utf-8").write(s)
