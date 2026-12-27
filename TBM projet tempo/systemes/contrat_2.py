import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/CONTRAT.md"; s = open(p, encoding="utf-8").read(); assert "Version 2" not in s and s.count("Version 1, 24/12/2026.") == 1
s = s.replace("Version 1, 24/12/2026.", "Version 2, 24/12/2026 au soir (ajouts en fin de fichier).")
s = s.rstrip() + """

## I. Ajouts de la version 2
| Nom | Auteur | Sens |
|---|---|---|
| `TRQ_DISPO` | SYS | couple disponible dans l'air du moment, % : haut de l'arc vert de la jauge, limite tenue par le FADEC |
| `ABANDON_DEMANDE` | MOD, TAB | 1 = interrompre le démarrage en cours ; SYS le remet à 0 |
| `VENTIL_MANUELLE` | MOD, TAB | 1 = ventilation manuelle de 30 s (ENGINE MODE sur OFF, puis STARTER) ; SYS le remet à 0 |
| `VIB_X` `VIB_Y` | SYS | mouvement de la planche de bord, en millimètres |
| `TAB_UNITES` P | TAB | somme de 1 = kg, 2 = litres, 4 = mètres ; 0 = unités du manuel |
| `SYS_*` | SYS | variables internes, à ne pas lire. `SYS_T1` > 0 = les systèmes tournent |

`CAS_NP2000` et `CAS_FADEC` : """
src = open("H:/TBM 980/TBM 960/TBM projet tempo/systemes/source.py", encoding="utf-8").read(); print("NP2000 ecrit :", "CAS_NP2000" in src, "; CAS_FADEC ecrit :", "CAS_FADEC" in src)
s += "réservés, aucun code ne les écrit encore (toujours 0).\n" if "CAS_NP2000" not in src and "CAS_FADEC" not in src else "écrits par SYS.\n"
open(p + ".neuf", "w", encoding="utf-8").write(s); os.replace(p + ".neuf", p); print("ok")
