import os
def r(p, L):
    s = open(p, encoding="utf-8", newline="").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p)
T = "H:/TBM 980/TBM 960/TBM projet tempo/"
r(T + "systemes/source.py", [("(0.000857, 0.87), (0.000889, 0.91), (0.000922, 0.94), (0.000957, 0.98), (0.000992, 1)]", "(0.000857, 0.92), (0.000889, 0.96), (0.000922, 0.99), (0.000957, 1)]")])
r(T + "essai_2312/cfg_070.py", [('    for n, (v, note) in H.items(): cle(n, v, note)\n', '''    for n, (v, note) in H.items(): cle(n, v, note)
    s = r(s, nl, "; Densite de l'air (slug/ft3) : part du couple. 100 % jusqu'a 27 000 ft, puis 98, 94, 91 et 87 % a 28 000, 29 000, 30 000 et 31 000 ft [O1 5.11.6]\\n", "; Densite de l'air (slug/ft3) : part du couple. C'est le FADEC de l'avion (modele TBM960_HELICE.xml, SYS_LOI) qui limite le couple au maximum des tableaux du manuel [O1 5.11] ; cette table lui laisse 4 a 5 % de marge\\n")
''')])
print("ok")
