"""liste_envers.py <sortie.txt> <dossier images> <zone ec|issue> : vues tout autour de chaque mecanisme, a plusieurs etats (repere H en pouces)."""
import sys, math
S, D, Z = sys.argv[1:4]; L = []
def tour(nom, c, large, etat, az, el, focale=70):
    for a in az:
        for e in el:
            d = (math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e)), math.sin(math.radians(a)) * math.cos(math.radians(e)))
            L.append("%s/%s_a%d_e%d.png;%s;%.3f,%.3f,%.3f;%g;%s;%g" % (D, nom, a, e, ",".join("%g" % v for v in c), *d, large, etat, focale))
if Z == "ec":
    # escalier deplie : tout autour (azimut 0 = depuis la gauche de l'avion, 90 = depuis le nez, 180 = depuis la cabine)
    tour("escD", (32, -22, -207), 58, "cabine:1", (-75, -40, 0, 40, 75), (-12, 18, 50)); tour("escI", (24, -14, -207), 40, "cabine:1", (150, 180, 210), (40, 70))
    tour("esc75", (28, -6, -207), 60, "cabine:.75", (-60, 0, 60), (-10, 30)); tour("esc56", (21, 0, -207), 46, "cabine:.56", (-55, 0, 55), (-10, 25)); tour("esc0", (18, 2, -209), 34, "cabine:0", (150, 180, 210), (15, 45), 24); tour("esc50", (20, 2, -209), 40, "cabine:.5", (-40, 0, 40), (10,)); tour("escDP", (30, -30, -206), 26, "cabine:1", (-60, 0, 60, 120, 240), (-10, 35))
    # marchepied
    tour("mpD", (28, -20, -140), 34, "pilote:1", (-70, -35, 0, 35, 70), (-10, 20, 50)); tour("mpI", (24, -12, -140), 24, "pilote:1", (170,), (60,)); tour("mp84", (26, -14, -140), 34, "pilote:.84", (-45, 0, 45), (0, 35)); tour("mp66", (22, -8, -138), 30, "pilote:.66", (-45, 0, 45), (0, 40))
    # coffre
    tour("sou1", (22, 0, -84), 52, "soute:1", (-65, -35, 0, 35, 65), (-15, 12, 40)); tour("souP", (34, 11, -84), 36, "soute:1", (-70, -30, 0, 30, 70), (-45, -15, 30)); tour("souI", (10, -3, -84), 26, "soute:1", (-35, 0, 35), (-15, 10, 30)); tour("sou5", (28, 2, -84), 46, "soute:.5", (-50, 0, 50), (-20, 15)); tour("sou0", (25, -4, -84), 34, "soute:0", (-40, 0, 40), (0,)); tour("souH", (12, 7, -84), 18, "soute:1", (-30, 0, 30), (-35, -18))
    # prise de parc
    tour("gpu1", (21, -21, -69.3), 20, "gpu:1", (-70, -35, 0, 35, 70), (-35, 0, 30)); tour("gpuP", (19, -17.5, -69.3), 9, "gpu:1", (-40, 0, 40), (-35, -10, 10)); tour("gpu5", (22, -20, -69.3), 18, "gpu:.5", (-50, 0, 50), (-30, 10)); tour("gpu0", (22, -19, -69.3), 12, "gpu:0", (0,), (-10,))
else:
    tour("iss0", (-20, 20, -183), 34, "issue:0", (0, -35, 35), (0, 35), 24); tour("iss0e", (-24, 18, -183), 40, "issue:0", (180, 150, 210), (10,)); tour("iss3", (-20, 20, -183), 40, "issue:.3", (0, 180, 150, 210), (10, 35), 35); tour("iss6", (-14, 18, -183), 46, "issue:.6", (0, 180, 140, 220), (10, 40), 35)
    tour("iss1", (-12, 8, -183), 50, "issue:1", (0, 40, 180, 140, 220), (15, 45), 35); tour("iss1c", (-24, 16, -183), 40, "issue:1", (180, 150, 210, 0), (0, 25), 35)
open(S, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print(len(L), "vues")
