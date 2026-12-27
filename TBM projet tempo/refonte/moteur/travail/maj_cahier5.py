# -*- coding: utf-8 -*-
F = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/CAHIER.md"; t = open(F, encoding="utf-8").read()
def r(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("- Inox trop clair et satiné : le vrai est presque un miroir, contrasté, doré près des soudures (rugosité 0,12 à 0,18 au lieu de 0,27).",
  "- Inox trop clair et satiné : le vrai est presque un miroir, contrasté, doré près des soudures (rugosité 0,12 à 0,18 au lieu de 0,27). Coude du bas mesuré sur la planche 18 : nous 165 de clarté et 0,96 de contraste, vrai 109 et 1,92 ; une partie vient du décor uni de nos rendus.")
open(F, "w", encoding="utf-8", newline="\n").write(t); print(t.count("\n"), "lignes")
