exec(open("travail/pose_grains.py",encoding="utf-8").read().split('R("jeu.py"')[0])
R("jeu.py",[
('    n = Noeud("COCKPIT_LOIN", (0, 0, 0)); n.prims[base] =','''    aire = lambda r: float(np.linalg.norm(np.cross(r[0][r[3][:, 1]] - r[0][r[3][:, 0]], r[0][r[3][:, 2]] - r[0][r[3][:, 0]]), axis=1).sum()); R_.sort(key=aire, reverse=True); tot0 = len(R_)
    while len(R_) > 1 and sum(len(r[0]) for r in R_) > 340: R_.pop()      # les plus petites pieces partent : il faut de la place pour les sommets doubles de face_au_jour
    print("  dernier niveau : %d pieces gardees sur %d" % (len(R_), tot0))
    n = Noeud("COCKPIT_LOIN", (0, 0, 0)); n.prims[base] ='''),
('return {"COCKPIT_LOIN": n}','return {"COCKPIT_LOIN": n}'),
])
