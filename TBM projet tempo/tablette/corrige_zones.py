# -*- coding: utf-8 -*-
"""24/12/2026, 18 h : le jeu prend le cadre cliquable pour une boite pleine, l'ecran est recouvert. Cadre remplace par deux petites zones sur les pinces de droite, orientees comme la tablette ; infobulles et vue en anglais."""
import os
S = "H:/TBM 980/TBM 960/TBM projet tempo/tablette/src/"
def r(f, L):
    s = open(S + f, encoding="utf-8", newline="").read()
    for a, b, n in L: assert s.count(a) == n, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(S + f + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(S + f + ".neuf", S + f); print("ok", f)
r("fabrique_tablette.py", [
 ('def zones(A, C):\n    """zones de clic invisibles (repere de la tablette, puis de la planche)"""\n    Z = {}; m = Maille()\n    for a, b in (((-.1325, -.0072, -.0925), (-.1228, .0060, .0925)), ((.1228, -.0072, -.0925), (.1325, .0060, .0925)), ((-.1228, -.0072, -.0925), (.1228, .0060, -.0828)), ((-.0800, -.0072, .0828), (.1228, .0060, .0925))): m.tri(*boite_mat(A, C, np.array(a), np.array(b), "LOGEMENT", "xXyzZ"), 0)      # cadre autour de l\'ecran, sans la vitre ni le bouton rouge\n    Z["TAB_ZONE_TABLETTE"] = m.fin(); m = Maille(); m.tri(*boite_mat(A, C, np.array([-.1140, -.0078, .0828]), np.array([-.0802, .0080, .0975]), "LOGEMENT", "xXyYzZ"), 0); Z["TAB_ZONE_BOUTON"] = m.fin()\n',
  '# zones de clic posees sur la tablette, dans son repere (x vers la droite de la page, z vers le haut, -y vers le pilote). Le jeu prend la BOITE du noeud, pas ses triangles (vu dans le jeu le 24/12/2026) : chaque zone est\n# une petite boite, sur un noeud oriente comme la tablette, entierement hors de l\'ecran (|z| < .082) pour que la page recoive les clics\nZONES_TAB = {"TAB_ZONE_BOUTON": ((-.1140, -.0078, .0850), (-.0802, .0080, .0975)), "TAB_ZONE_PINCE_H": ((.0406, -.0110, .0850), (.0714, .0180, .0975)), "TAB_ZONE_PINCE_B": ((.0406, -.0110, -.0975), (.0714, .0180, -.0850))}\n\n\ndef zones(A, C):\n    """zones de clic invisibles (repere de la tablette, puis de la planche)"""\n    Z = {}\n    for n, (a, b) in ZONES_TAB.items(): m = Maille(); m.tri(*boite_mat(A, C, np.array(a), np.array(b), "LOGEMENT", "xXyYzZ"), 0); Z[n] = m.fin()\n', 1),
 ('"TAB_ZONE_TABLETTE": gr(C), "TAB_ZONE_BOUTON": gr(C), ', '', 1),
 ('"TAB_ZONE_LOGEMENT": gr((XS, YF, FACE))}; par = {', '"TAB_ZONE_LOGEMENT": gr((XS, YF, FACE))}; t.update({n: gr(C + A @ (np.array(a) + np.array(b)) / 2) for n, (a, b) in ZONES_TAB.items()}); par = {', 1),
 ('                V, No, Uv, T = sommets(D[n], t[n]); nt[n] = len(T);', '                if n in ZONES_TAB: e["rotation"] = [float(v) for v in quat(A)]; D[n] = [(D[n][0] - t[n]) @ A + t[n], D[n][1] @ A] + list(D[n][2:])      # sommets dans les axes de la tablette, noeud tourne\n                V, No, Uv, T = sommets(D[n], t[n]); nt[n] = len(T);', 1),
])
s = open(S + "fabrique_tablette.py", encoding="utf-8").read(); i = s.index("par = {"); print(s[i:i + 420])
r("comportement.py", [
 ("<!-- Clic sur le cadre de la tablette, autour de l'écran : elle se range dans la planche -->", "<!-- Clic sur une pince de droite : la tablette se range dans la planche. Pas de zone autour de l'écran : le jeu prend la boîte entière du noeud, la page ne recevrait plus les clics -->", 1),
 ("'Tablette : la ranger dans la planche'", "'Tablet: stow'", 1), ("'Tablette : la poser sur la vitre'", "'Tablet: mount on window'", 2), ("'Logement de la tablette : la ranger ici'", "'Tablet: stow here'", 1), ("'Tablette : éteindre'", "'Tablet: screen off'", 1), ("'Tablette : allumer'", "'Tablet: screen on'", 1),
])
