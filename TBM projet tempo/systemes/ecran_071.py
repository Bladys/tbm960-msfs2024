import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/paquet/PackageSources/Copys/rays-aircraft-tbm960-nez/Ecran/TBM960_Ecran.js"; s = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"
a = '\t\t{ n: 2, texte: "LIMAILLE HUILE", delai: 0.5, test: V => V.casLimaille > 1.5 },' + nl; assert s.count(a) == 1 and "MANETTE PAS AU RALENTI" not in s
assert s.count("\"GENERAL ENG THROTTLE LEVER POSITION:1\"") == 1
s = s.replace(a, a + '\t\t{ n: 2, texte: "MANETTE PAS AU RALENTI", delai: 0.5, test: V => Math.round(V.fadec) === 2 && Math.abs(V.manette) > 2 },' + nl)
open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print("ok", len(s))
