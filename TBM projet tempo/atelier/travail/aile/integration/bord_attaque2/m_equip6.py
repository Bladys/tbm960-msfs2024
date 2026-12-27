M = [
 ("def tube_pitot(prof, r, tip, z0=.90, conge=.28, coude=1.15, xc=3.20, m=8):", "def tube_pitot(prof, r, tip, z0=.90, conge=.28, coude=1.15, xc=3.20, m=10):"),
 ("    for g in (0, 8, 16, 24, 32, 41, 64, 90): a = math.radians(g); d = np.array([-math.cos(a), math.sin(a)]); k = g / 90; S.append(sec(np.array([px, pz]), d, conge, dehors(d), k * k * (3 - 2 * k)))",
  "    dirs = [math.atan2(prof + r - coude * (1 - math.sin(b)) - pz, px + .9575 - coude * (1 - math.cos(b))) for b in np.radians(np.linspace(0, 90, 8))] + [math.radians(g) for g in (56, 73, 90)]      # le dos du coude avance de 13 degrés par section\n"
  "    for a in dirs: d = np.array([-math.cos(a), math.sin(a)]); k = max(a, 0) * 2 / PI; S.append(sec(np.array([px, pz]), d, conge / math.cos(min(a, 0)), dehors(d), k * k * (3 - 2 * k)))"),
 ('mat = "chrome" if i < 9 else', 'mat = "chrome" if i <= len(dirs) else'),
 ("pc = (dos[5] + dos[6]) / 2; nc = norme(np.cross((0, 1, 0), dos[6] - dos[5]))", "pc = (dos[7] + dos[8]) / 2; nc = norme(np.cross((0, 1, 0), dos[8] - dos[7]))"),
 ("vis = T.seme(petite_vis(.21, 8), [M @ q for q in L]); vis = vis + T.seme(petite_vis(.20, 7),", "vis = T.seme(petite_vis(.21, 12), [M @ q for q in L]); vis = vis + T.seme(petite_vis(.20, 12),"),
]
