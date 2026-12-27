# -*- coding: utf-8 -*-
"""Ajoute SYS_TENUE : l'avion arrete, freins serres a fond, ne glisse plus quand la poussee monte. Essaye dans le jeu avant (Essais_tenue5.exe, option cale=1) : 5 371 lb a 100 % de couple, 0,45 m en 20 s. Se relance sans risque."""
import os
D = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/"
def lit(f): return open(D + f, encoding="utf-8", newline="").read()
def ecrit(f, s): open(D + f + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(D + f + ".neuf", D + f)
def r(s, a, b, n=1):
    if b in s: return s
    assert s.count(a) == n, (a[:60], s.count(a)); return s.replace(a, b)
s = lit("source.py"); nl = "\r\n" if "\r\n" in s else "\n"
s = r(s, '    "QDYN": "(A:DYNAMIC PRESSURE, psf)",' + nl, '    "QDYN": "(A:DYNAMIC PRESSURE, psf)",' + nl + '    "FREIN_PARC": "(A:BRAKE PARKING POSITION, Bool)",' + nl + '    "TRACTION": "(A:PROP THRUST:1, pounds)",' + nl + '    "ETAT_SOL": "(A:SURFACE CONDITION, Enum)",' + nl + '    "A_MOI": "(A:IS USER SIM, Bool)",' + nl)
s = r(s, '    "NG_ACTIF": "(&gt;A:TURB ENG COMMANDED N1 OVERRIDE ACTIVE:1, Bool)",' + nl, '    "NG_ACTIF": "(&gt;A:TURB ENG COMMANDED N1 OVERRIDE ACTIVE:1, Bool)",' + nl + '    "VITESSE_Z": "(&gt;A:VELOCITY BODY Z, feet per second)",' + nl)
T = '''# ----------------------------------------------------------------------------------------------------------------- 9. tenue a l'arret (30 Hz)
# Le manuel fait mettre le couple maximal avant de lacher les freins (decollage court, des 5 512 lb) [O]. Le jeu plafonne l'adherence des pneus : sous 5 900 lb environ, l'avion partait avant la pleine puissance [M].
# Arrete, les deux pedales a fond (ou le frein de parc), sur piste dure et seche, sa vitesse vers l'avant est remise a zero : il reste en place. Une seule pedale, une pedale relachee, l'herbe ou une piste mouillee : le jeu fait seul.
TENUE = """
dur = A_SURFACE == 0 or A_SURFACE == 4 or A_SURFACE == 9 or A_SURFACE == 10 or (A_SURFACE >= 16 and A_SURFACE <= 20) or A_SURFACE == 23
serre = A_FREIN_PARC or min(A_FREIN_G, A_FREIN_D) > 90
L_SYS_TENUE = A_A_MOI and A_SOL and dur and A_ETAT_SOL == 0 and serre and A_VSOL < 0.6 and A_TRACTION > 800
if L_SYS_TENUE:
    A_VITESSE_Z = 0
"""

'''.replace("\n", nl)
if "TENUE = " not in s: assert s.count("COMPOSANTS = [") == 1; s = s.replace("COMPOSANTS = [", T + "COMPOSANTS = [")
s = r(s, '("SYS_EFFORTS", 15, EFFORTS)]', '("SYS_EFFORTS", 15, EFFORTS), ("SYS_TENUE", 30, TENUE)]')
ecrit("source.py", s)
s = lit("assemble.py"); s = r(s, '"SYS_EFFORTS": "Efforts estimés aux commandes, en livres, pour la tablette"}', '"SYS_EFFORTS": "Efforts estimés aux commandes, en livres, pour la tablette",\n       "SYS_TENUE": "Tenue à l\'arrêt : freins serrés à fond sur piste dure et sèche, l\'avion reste en place à pleine puissance, même léger"}'.replace("\n", "\r\n" if "\r\n" in s else "\n")); s = s.replace("huit morceaux", "neuf morceaux"); ecrit("assemble.py", s)
s = lit("essais.py"); s = r(s, '"SYS_EFFORTS": "EFFORTS"}[nom]', '"SYS_EFFORTS": "EFFORTS", "SYS_TENUE": "TENUE"}[nom]')
s = r(s, 'entiers = {"FEU",', 'entiers = {"FREIN_PARC", "ETAT_SOL", "A_MOI", "FEU",'); ecrit("essais.py", s); print("fait")
