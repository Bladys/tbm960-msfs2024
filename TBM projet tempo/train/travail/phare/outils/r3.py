L=[
# bras : un point avant et un point apres le decrochement de profondeur
('''    for y, g in ((h, .0008), (h - e, -.0008)):      # un point de plus sur le dessus et le dessous du bras : la profondeur change entre la plaque et lui
        c.insert([j for j, q in enumerate(c) if abs(q[1] - y) < 1e-6 and q[0] > b + .01][0] + 1, (.90, y + g))
''','''    for y, g, u in ((h, .0008, (.90, .81)), (h - e, -.0008, (.81, .90))):                # deux points de plus sur le dessus et le dessous du bras : la profondeur change entre la plaque et lui
        j = [j for j, q in enumerate(c) if abs(q[1] - y) < 1e-6 and q[0] > b + .01][0] + 1; c[j:j] = [(u[0], y + g), (u[1], y + g)]
'''),
('m = (p.v[:, 2] < -PROF + .03) & (p.v[:, 0] < .60)','m = (p.v[:, 2] < -PROF + .03) & (p.v[:, 0] < .85)'),
# pied gauche : bord arriere en biais, pour passer devant le bossage du corps
('+ [(-1.255, PIED), (-1.300, PIED)]; d =','+ [(-1.060, PIED), (-1.255, PIED), (-1.300, PIED)]; d ='),
('[Z_G[0]] * (n - 2) + [-1.50, -1.44]','[Z_G[0]] * (n - 3) + [-1.53, -1.48, -1.42]'),
('x, z = -1.047, -1.410; p = p + revolution([(0, 0), (0, .125), (.022, .116), (.044, .070), (.048, 0)]','x, z = -1.047, -1.400; p = p + revolution([(0, 0), (0, .117), (.022, .108), (.044, .066), (.048, 0)]'),
]
