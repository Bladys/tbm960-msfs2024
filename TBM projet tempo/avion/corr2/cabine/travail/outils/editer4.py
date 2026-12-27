import sys
R=sys.argv[1]
def rem(f,L):
    b=open(R+"/"+f,"rb").read(); nl=b"\r\n" if b"\r\n" in b else b"\n"
    for a,c in L:
        a=a.encode("utf-8").replace(b"\n",nl); c=c.encode("utf-8").replace(b"\n",nl); n=b.count(a)
        if n!=1: print("ABANDON",f,n,a[:90]); sys.exit(1)
        b=b.replace(a,c)
    open(R+"/"+f,"wb").write(b); print("ok",f,len(L))
rem("pieces_fus_cabine.py",[
 # dedans#1 soute : marge de plus
 ("d + np.where(np.abs(T_SOUTE) > .85, .32, .12))]","d + np.where(np.abs(T_SOUTE) > .85, .32, .22))]"),
 # fichiers#6 : bande a droite de la planche
 ("-21.75, 21.75, .12, \"noir_satin\", bas=.12).T(MX)\n",
  "-21.75, 21.75, .12, \"noir_satin\", bas=.12).T(MX)\n    for s in (-1, 1): p += extrusion([(-112.0, 8.955), (-113.105, 8.885), (-113.252, 8.703), (-115.089, 4.622), (-115.04, 4.35), (-112.0, 5.0)], min(s * 21.02, s * 21.63), max(s * 21.02, s * 21.63), fin=\"noir_satin\").T(MX)          # bout vu a cote des platines : une face a part ; la grande face, presque toute cachee derriere elles, est retiree a l'export\n"),
])
rem("pieces_fus_vitrage.py",[
 # fichiers#6 : dos du conge vu du dehors a travers la vitre teintee
 ("    G.append(nappe_boucle(P, np.stack([N[:-1], N[1:]], 1), T.longueur(C), x * float(l.mean()) + 500, [CREME] * (r - 1)))\n",
  "    G.append(nappe_boucle(P, np.stack([N[:-1], N[1:]], 1), T.longueur(C), x * float(l.mean()) + 500, [CREME] * (r - 1)))\n    Q = P[:2] - .03 * N[:2] / np.linalg.norm(N[:2], axis=2, keepdims=True); G.append(nappe_boucle(Q, -np.stack([N[:1], N[1:2]], 1), T.longueur(C), np.array([650, 650 + .45 * float(l.mean())]), [\"gris_boitier\"]))      # dos du bas du conge, double a .03 in derriere lui : du dehors, on le voit dans le bord de la vitre teintee\n"),
])
