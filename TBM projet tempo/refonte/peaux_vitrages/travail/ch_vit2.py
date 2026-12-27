# -*- coding: utf-8 -*-
# pieces_fus_vitrage, second passage : joints pris a cote du plan de moulage
L = []
def r(a, b): L.append((a, b))
r('''    b = RB.B[bande]; y = np.array([q[1] for u in p.uv for q in u]); m, h = (y.min() + y.max()) / 2, b["haut_mm"] / 25.4; p.uv = [[((x - 500 * math.floor(x / 500)) * 25.4 / b["tuile_mm"], b["v0"] + (b["v1"] - b["v0"]) * (.5 + (z - m) / h)) for x, z in u] for u in p.uv]; return p
''', '''    b = RB.B[bande]; y = np.array([q[1] for u in p.uv for q in u]); h = b["haut_mm"] / 25.4; ou = (lambda z: min(2.0 / 25.4 + z - y.min(), .47 * h)) if bande == "joint_lisse" else (lambda z: z - (y.min() + y.max()) / 2)      # joint_lisse : a 2 mm du plan de moulage, dont l'arete ferait un trait clair au milieu du joint
    p.uv = [[((x - 500 * math.floor(x / 500)) * 25.4 / b["tuile_mm"], b["v0"] + (b["v1"] - b["v0"]) * (.5 + ou(z) / h)) for x, z in u] for u in p.uv]; return p
''')
