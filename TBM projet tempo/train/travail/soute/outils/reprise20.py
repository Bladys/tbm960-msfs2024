p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:130]))
    s=s.replace(a,b)
r('''def rivet(r=.085, h=.035, fin=KAKI, n=7): return revolution([(-.02, 0), (-.02, r), (h, 0)], n, fin, seuil=20)
''','''def rivet(r=.085, h=.035, fin=KAKI, n=7):
    """Petite tete bombee : pointe en h, dessous cache ferme par une seule face."""
    c = cercle(0, 0, r, n); return Piece().ajoute([(x, y, -.02) for x, y in c] + [(0, 0, h)], [(i, (i + 1) % n, n) for i in range(n)] + [tuple(range(n))[::-1]], [[c[i], c[(i + 1) % n], (0, 0)] for i in range(n)] + [[(x + 3 * r, y) for x, y in c][::-1]], fin)
''')
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
