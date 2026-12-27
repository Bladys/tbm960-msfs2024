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
 # dedans#6 : dessus et dessous de la sangle coupes suivant la meme diagonale
 ("    return nappe(G, fin, coupe=0)\n",
  "    p = nappe(G, fin, coupe=0)\n    for i in range(2, 4 * (len(P) - 1), 4): p.f[i], p.uv[i] = p.f[i][1:] + p.f[i][:1], p.uv[i][1:] + p.uv[i][:1]          # dessus et dessous coupes suivant la meme diagonale : la ou la sangle se vrille, le dessous passait devant le dessus et le carreau manquait\n    return p\n"),
 # dedans#7 : arche
 ("+ np.where((a > -242) & (P[:, 0] > .5) & (P[:, 1] > 27), .25, 0)          # sous le bandeau de l'arche a gauche","+ np.where((a > -242) & (P[:, 0] > .5) & (P[:, 1] > 22.5), .25, 0)          # sous le bandeau de l'arche a gauche ; la facette de 7 in qui part de y = 23 le traversait par sa corde"),
])
rem("pieces_fus_vitrage.py",[
 ("np.full(n, -2.76), np.full(n, -2.60)]\n","-2.76 - .15 * f, -2.60 - .12 * f]          # en haut, la collerette passe franchement sous le bord du plafond\n"),
])
