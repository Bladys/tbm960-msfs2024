S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/"
def rempl(f, L):
    t = open(S + f, encoding="utf-8", newline="").read()
    for a, b in L:
        n = t.count(a)
        if n != 1: raise SystemExit("%s : %d fois : %s" % (f, n, a[:90]))
        t = t.replace(a, b)
    open(S + f, "w", encoding="utf-8", newline="").write(t); print("ecrit", f, len(L))

rempl("pieces_capot.py", [
('''        # UV : longueur le long du bord, la meme pour tous les rangs, et longueur developpee du profil : dans l'arrondi, la station avance bien moins vite que la peau
''', '''        # UV : longueur le long du bord, la meme pour tous les rangs, et longueur developpee du profil : dans l'arrondi, la station avance bien moins vite que la peau ; chaque cote a sa place, sinon ils partagent les memes pixels
'''),
('''lz = longueur(Z[:, :2]); lz = lz * l_[-1] / lz[-1]
        W = [(l, v) for m in v_ for l, v in zip(l_, m)] + [(l, float(np.interp(l, l_, v_[-1] + S_RACC - T[-1][:, 2]))) for l in lz]
''', '''lz = longueur(Z[:, :2]); lz = lz * l_[-1] / lz[-1]; k_ = 0.0 if c > 0 else 300.0
        W = [(k_ + l, v) for m in v_ for l, v in zip(l_, m)] + [(k_ + l, float(np.interp(l, l_, v_[-1] + S_RACC - T[-1][:, 2]))) for l in lz]
'''),
])
rempl("atlas.py", [
('''        return max(x[3] for x in lu) > .3 and any(tout.ray_cast(Vector(R.vers(q, c, k) + x[4] * .03), Vector(x[4]), 4.0)[0] is not None for k in (.02, .30) for q, x in zip(P, lu))
''', '''        if max(x[3] for x in lu) <= .3: return False
        n_ = Vector(norme(sum(x[4] for x in lu))); B = [q for i, q in enumerate(P) for q in (q, (q + P[i - 1]) / 2)]      # rayons vers le dehors, depuis tout le dessus de la face : une grande face peut n'etre couverte qu'au milieu
        return any(tout.ray_cast(Vector(c + (q - c) * t) + n_ * .03, n_, 4.0)[0] is not None for t in (.02, .35, .65, .97) for q in B)
'''),
])
