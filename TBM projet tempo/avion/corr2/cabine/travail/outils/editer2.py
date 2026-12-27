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
 # dedans#1, partie soute : le dos se coupe suivant la meme diagonale que la face
 ("Q += [f, tuple(o + q for q in f[::-1])]; U += [w, [(x * .1 - 400, y * .1) for x, y in w[::-1]]]; M += [fin, fin_dos or fin]\n",
  "Q += [f, tuple(o + f[q] for q in (0, 3, 2, 1))]; U += [w, [(w[q][0] * .1 - 400, w[q][1] * .1) for q in (0, 3, 2, 1)]]; M += [fin, fin_dos or fin]          # le dos part du meme coin : un carreau gauche se coupe des deux cotes suivant la meme diagonale, sinon le dos passe devant la face\n"),
 # dedans#6
 ("    if b @ N[0] < 0: Q = [q[::-1] for q in Q]\n    d = np.r_[s, s];",
  "    Q = [q[::-1] if np.cross(V[q[2]] - V[q[0]], V[q[3]] - V[q[1]]) @ (N[q[0]] + N[q[3]]) < 0 else q for q in Q]          # chaque carreau regarde du cote de N : l'objet est exporte dans le sens ou il est cree\n    d = np.r_[s, s];"),
])
