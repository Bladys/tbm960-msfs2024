# Calcul des decalages InitialXyz et des angles InitialPbh de cameras.cfg.
# Outil de verification, a ne pas mettre dans le paquet.
#
#   python calcul_cameras.py                 tableau des valeurs
#   python calcul_cameras.py --essai <cfg>   ecrit un cameras.cfg minimal pour rendu_cameras.py
#
# Chaque vue fixe est definie par sa position et par le point qu'elle regarde, dans le repere de l'avion :
# X droite, Y haut, Z avant, en metres depuis le datum, axe de l'helice a Y = 0.
import math
import sys

OEIL_FT = (-14.875, -0.95, 2.10)  # longitudinal, lateral, vertical, en pieds (cle eyepoint)
OEIL = (OEIL_FT[1] * 0.3048, OEIL_FT[2] * 0.3048, OEIL_FT[0] * 0.3048)

VUES = [  # titre, position, point vise, InitialZoom
    ("NEZ_TROIS_QUARTS", (-2.05, 0.55, 0.90), (-0.05, 0.02, -1.55), 0.35),
    ("HELICE_FACE", (0.75, 0.25, 1.85), (0.0, 0.06, -1.10), 0.35),
    ("PRISE_AIR", (0.10, -0.80, -0.05), (0.0, -0.42, -1.25), 0.35),
    ("ECHAPPEMENT_GAUCHE", (-1.35, 0.12, -2.55), (-0.50, -0.02, -1.80), 0.35),
    ("MOTEUR_PORTE_GAUCHE", (-1.55, 0.30, -2.46), (-0.15, 0.03, -2.46), 0.35),
    ("COTE_DROIT", (2.90, 0.10, -1.72), (0.0, -0.06, -1.72), 0.35),
    ("DESSUS_ARRIERE", (-1.20, 1.55, -4.70), (0.0, -0.15, -2.00), 0.35),
]


def angles(p, t):
    dx, dy, dz = (t[i] - p[i] for i in range(3))
    cap = math.degrees(math.atan2(dx, dz))
    tangage = math.degrees(math.atan2(-dy, math.hypot(dx, dz)))
    return tangage, cap


def main():
    lignes = []
    print("oeil en metres : X %.4f  Y %.4f  Z %.4f" % OEIL)
    for titre, p, t, z in VUES:
        dec = [p[i] - OEIL[i] for i in range(3)]
        tan, cap = angles(p, t)
        print(f"{titre:<22} avion {p}  InitialXyz = {dec[0]:.2f}, {dec[1]:.2f}, {dec[2]:.2f}   "
              f"InitialPbh = {tan:.1f}, 0.0, {cap:.1f}   zoom {z}   champ v {math.degrees(math.atan(z * 3.3125)):.1f}")
        lignes.append((titre, dec, tan, cap, z))
    if "--essai" in sys.argv:
        with open(sys.argv[sys.argv.index("--essai") + 1], "w", encoding="ascii") as f:
            f.write("[VIEWS]\neyepoint = %s, %s, %s\n" % OEIL_FT)
            for i, (titre, d, tan, cap, z) in enumerate(lignes):
                f.write(f"[CAMERADEFINITION.{i}]\nTitle = \"{titre}\"\nOrigin = \"Virtual Cockpit\"\nInitialZoom = {z}\n"
                        f"InitialXyz = {d[0]:.2f}, {d[1]:.2f}, {d[2]:.2f}\nInitialPbh = {tan:.1f}, 0.0, {cap:.1f}\n")


if __name__ == "__main__":
    main()
