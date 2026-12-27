P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# le dessous du compas superieur n'est epais que sous les flancs ; il s'amincit vers le passage, ou loge la tresse quand l'amortisseur est ecrase
r("""    def corps(P):
        x, s, w = P.T; a = np.abs(w - wc);""", """    def dessous(x, s):                                                                                                                 # hauteur du bord oppose ; sur le compas superieur il s'amincit entre les pieds, ou loge la tresse amortisseur ecrase [E]
        e = np.interp(s, S_E, em); k = np.clip((1.30 - np.abs(x)) / .35, 0, 1); return e - k * k * (3 - 2 * k) * np.interp(s, S_E, MINCE) if haut else e

    def corps(P):
        x, s, w = P.T; eb = dessous(x, s); a = np.abs(w - wc);""")
r("np.maximum(w - hd, -w - np.interp(s, S_E, em))", "np.maximum(w - hd, -w - eb)")
r("h = np.where(w > wc, hd - wc, np.interp(s, S_E, em) + wc)", "h = np.where(w > wc, hd - wc, eb + wc)")
r("EP, WC, AME = .095, .015, .105 ", "MINCE = [.12, .11, .03, .005, 0, 0]               # amincissement du dessous du compas superieur au milieu, entre les pieds [E]\nEP, WC, AME = .095, .015, .105 ")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj68 ok")
