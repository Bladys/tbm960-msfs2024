import sys
R=sys.argv[1]
def rem(f,L):
    b=open(R+"/"+f,"rb").read(); nl=b"\r\n" if b"\r\n" in b else b"\n"
    for a,c in L:
        a=a.encode("utf-8").replace(b"\n",nl); c=c.encode("utf-8").replace(b"\n",nl); n=b.count(a)
        if n!=1: print("ABANDON",f,n,a[:90]); sys.exit(1)
        b=b.replace(a,c)
    open(R+"/"+f,"wb").write(b); print("ok",f,len(L))
rem("pieces_fus_vitrage.py",[
 # dedans#0
 ("suite = np.broadcast_to(np.array([(E_DROITE, -F.GARNI), (E_DROITE - .09, -F.GARNI + .13)]), (len(b), 2, 2))\n","suite = np.broadcast_to(np.array([(E_DROITE, -F.GARNI), (E_DROITE - .09, -F.GARNI + .13), (.80, -2.10), (.50, -1.45)]), (len(b), 4, 2))          # le dos suit la face a distance : en une seule bande, il se vrillait et ressortait devant elle\n"),
 ("return anneau(k, b, r, [GRIS] + [CREME] * 8)\n","return anneau(k, b, r, [GRIS] + [CREME] * 10)\n"),
 # ouvrants#3
 ("(float(KI.point([(_u_y(y0 + .04, q, -2.70), q)], -2.70)[0, 0]), y0 + .04, q) for q in a]])","(float(KI.point([(_u_y(y0 + .04, q, -3.45), q)], -3.45)[0, 0]), y0 + .04, q) for q in a]])"),
 # ouvrants#6
 ('["joint_noir"] + ["primaire_vert"] * 5)      # le chant se voit dans la fente : garni de noir','["joint_noir"] * 3 + ["primaire_vert"] * 3)      # le chant se voit dans la fente, l\'aile et son bord sous le panneau qui s\'ouvre : garnis de noir'),
 # fichiers#6 : dos du pave
 ('"ecran"), [0] + [2 + 2 * i for i in range(len(C))])]','"ecran"), [0, 1] + [2 + 2 * i for i in range(len(C))])]'),
])
rem("pieces_fus_cabine.py",[
 # dedans#3
 ("(-96.0, -101.0, -106.0, -111.0, -114.0, -117.0); f = (0, .12, .26, .50, .74, 1.0)","(-96.0, -101.0, -106.0, -111.0, -114.0, -115.9); f = (0, .12, .26, .50, .74, 1.0)"),
 # dedans#2
 ("C_ = [(-117.9, YP + .02), (-117.65, -8.5), (-122.8, -8.5)","C_ = [(-115.1, YP + .02), (-115.1, -8.5), (-122.8, -8.5)"),
 # dedans#5
 ("A = np.linspace(-111.0, -143.2, 8); G = np.array([[(-_peau_x(v, a, -1, -2.7), v, a) for a in A] for v in (1.6, 3.9)] + [[(-_peau_x(yl(a) - .55, a, -1, -2.7), yl(a) - .55, a) for a in A]])","A = np.r_[-95.3, -100.5, -105.8, np.linspace(-111.0, -143.2, 8)]; h = lambda a: yl(a) + (.03 if a > -110 else -.55); G = np.array([[(-_peau_x(v, a, -1, -2.7), v, a) for a in A] for v in (1.6, 3.9)] + [[(-_peau_x(h(a), a, -1, -2.7), h(a), a) for a in A]])"),
 ("np.linspace(-3.28, 4.5, 3)): G = np.array([[(_peau_x(v, -113.45, 1, d), v, -113.50) for d in (-2.66, -1.6, -.64)] for v in R_])","np.linspace(-3.28, 10.6, 6)): G = np.array([[(_peau_x(v, -113.45, 1, d), v, -113.50) for d in (-2.66 if v < 6.9 else -2.53, -1.6, -.64)] for v in R_])"),
 # ouvrants#2
 ("[(-15.6, -238.27), (-13, -238.27), (-11, -238.25), (-5, -238.8), (1, -239.4)","[(-15.6, -239.05), (-13, -239.05), (-11, -238.95), (-5, -238.90), (1, -239.4)"),
])
