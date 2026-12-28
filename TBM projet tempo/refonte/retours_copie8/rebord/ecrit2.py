# ceinture d'un trait et plaque qui suit les deux plis (une seule fois ; originaux dans R8/sauve/passe3_1530)
S="refonte/porte6/src/"
def rem(f,*L):
    t=open(S+f,encoding="utf-8",newline="").read()
    for a,b in L: assert t.count(a)==1,(f,t.count(a),a[:80])
    for a,b in L: t=t.replace(a,b)
    open(S+f,"w",encoding="utf-8",newline="").write(t)
rem("peau.py",("(-151.6, 10.3), (-135.5, 10.4), (-131.5, 9.95), (-124.7, 8.8), (-116.6, 7.8),","(-151.6, 10.3), (-140, 10.40), (-137, 10.38), (-135.8, 10.31), (-134.6, 10.21), (-133.4, 10.06), (-132, 9.87), (-130, 9.60), (-124.7, 8.88), (-120, 8.25), (-116.6, 7.8),"),
 ("poste : limite relevee par `coque`","poste : un seul coude arrondi puis une droite, releve sur p14 et N964BL (retour du 28/12, trait orange ; retours_copie8/rebord/ceinture.py)"))
rem("pieces6_porte.py",
 ("U_CONS = 45.5 ","U_CONS = 47.0 "),
 ("U_PLI = 25.0                                                                          # mm au-dessus de l'arete de l'appui : les deux images du placard s'y touchent","U_PLI = 20.0                                                                          # cote du pli F1 sur la plaque : les deux images du placard s'y touchent (l'echelle se resserre entre F2 et F1 pour tomber juste dessus)"),
 ('e = K.ebrasement("vitre_porte6", 12.0, bord_mm=9.0, rangs=40, pas_mm=6, tendre=False)\n' if b"\r\n" not in open(S+"pieces6_porte.py","rb").read()[:3000] else 'e = K.ebrasement("vitre_porte6", 12.0, bord_mm=9.0, rangs=40, pas_mm=6, tendre=False)\r\n',"import pieces6_prise as PR; e = PR.nappe_porte(44, 6, 9.0)[0]"+("\r\n" if b"\r\n" in open(S+"pieces6_porte.py","rb").read()[:3000] else "\n")),
 ("n = len(e.V) // 41; G, NG = e.V.reshape(41, n, 3), e.N.reshape(41, n, 3);","n = len(e.V) // 45 - 1; G, NG = e.V.reshape(45, n + 1, 3)[:, :n], e.N.reshape(45, n + 1, 3)[:, :n];"),
 ("W = np.array([d[2][-1] for d in D]); hi = W - .6","s1 = np.array([d[2][22] for d in D]); W = np.array([d[2][-1] for d in D]) - s1 + U_PLI; hi = W - .6          # s1 : cote vraie du sommet de F1 (rang 5,5 de la coupe)"),
 ("[27.5, 26.5, 26, 24.8, 20.5, -.5, -4.8, -6, .2, 5.0, 9.0])","[23.5, 23.0, 23, 22.2, 19, 7, 4.4, 3.8, 3.6, 4.0, 5.5])"),
 ("tt = np.r_[-6.2, -4.5, -3, -1.5, 0, 1.5, 3, 5, 7.5, 10, 13, 17, 21, U_PLI, 29, 33, 37, 41, 45, 49, 53, 57, 60, 62, 64, 66, 68, 70, 72];","tt = np.r_[3.6, 4.6, 6.5, 9, 12, 14.5, 16, 17.3, 18.6, U_PLI, 21.4, 22.7, 24, 25.5, 29, 33, 37, 41, 45, 49, 53, 57, 60, 62, 64, 66, 68, 70, 72, 74, 76, 79, 82];"),
 ("u = np.clip(t, lo, hi); P, N","u = np.clip(t, lo, hi); u = np.where(u < U_PLI, u * s1 / U_PLI, s1 + u - U_PLI); P, N"),
 ("A l ~ 1477, un biseau court l'elargit jusqu'a l'arete ;","A l ~ 1477, un biseau court l'elargit, par-dessus le pli F1, jusqu'au bas du pan raide ;"))
