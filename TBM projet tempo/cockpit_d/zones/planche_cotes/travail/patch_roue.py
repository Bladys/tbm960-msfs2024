import os
F="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/familles.py"; s=open(F,encoding="utf-8").read()
a=s.index("    def roue(n, m):\n"); b=s.index("    def bande(n, k, e=0.0"); neuf='''    def roue(n, m):
        # joue bombee, creuse au milieu, petit moyeu plat a trou central : lu sur la photo E (joue gauche) ; l'autre joue faite pareille [E]
        D = [(9.0 + 7.7 * math.cos(t), 4.0 + (d - 4.0) * math.sin(t)) for t in np.linspace(0, PI / 2, m)]; k = 3 if m < 8 else 9; D += [(9.0 - 2.8 * s, d - .525 * (1 - math.cos(PI * s))) for s in np.linspace(0, 1, k)[1:]]
        D += [(3.15, d - 1.05), (3.0, d - .72)] if m < 8 else [(3.2, d - 1.05), (3.04, d - 1.0), (3.0, d - .85), (2.9, d - .74), (2.75, d - .7), (.95, d - .7), (.82, d - .78), (.8, d - 1.5)]
        one = tour(D, n, "noir_brillant", a0=0); g = one.T(cadre_local((0, yc, zc), (1, 0, 0), (0, 1, 0))); h = one.T(cadre_local((0, yc, zc), (-1, 0, 0), (0, 1, 0))); return g + h
'''
s=s[:a]+neuf+s[b:]; s=s.replace('{"MOBILE": roue(24, 5) + bande(24, 3) + bras(2)}','{"MOBILE": roue(24, 5) + bande(24, 3) + bras(2)}'); open(F+".neuf","w",encoding="utf-8").write(s); os.replace(F+".neuf",F); print("ok")
