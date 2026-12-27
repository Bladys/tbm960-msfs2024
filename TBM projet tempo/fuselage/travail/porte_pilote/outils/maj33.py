def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
t = ouvre("30_cadre.py")
t = rem(t, "    s = pas_s(pas=3.4, tol=.02, plus=en, fin=.55); h = ch(s); P0 = habit(s)[:, 0];", "    s = pas_s(pas=3.4, tol=.02, plus=en, fin=.55); zc = pas_s(s_y(Y_CLAIR_AR, True), S_RECEPT[0] - DEMI_REC, pas=2.6, tol=.02, fin=.55); s = np.sort(np.r_[s[(s < zc[2] - .3) | (s > zc[-1] - .1)], zc[2:-1]])          # memes abscisses que l'habillage dans le coin : les deux surfaces, tres proches, ne se croisent pas\n    h = ch(s); P0 = habit(s)[:, 0]; gc = .012 + .3 * np.maximum(P0[:, 0] + .02, 0);")
t = rem(t, "(P0[:, 0] + .012, P0[:, 1] - .07), (P0[:, 0] + .07, P0[:, 1] - .07)", "(P0[:, 0] + gc, P0[:, 1] - .07), (P0[:, 0] + gc + .058, P0[:, 1] - .07)")
ferme("30_cadre.py", t); print("ok")
