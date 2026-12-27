import sys
f=sys.argv[1]+"/mouv_aile_mecavolet.py"; s=open(f,encoding="utf8").read()
def rem(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rem("D_MOBILE = dict(", "FACETTE = dict(C=(5.7, 2.4), I=(7.0, -2.6), E=(8.0, 4.5))                              # [M] N2PD : l'arete est une facette tournee vers l'arriere, demi-largeur en haut et en bas (mm) : 11,5 -> 4,6 mm (C), 16 -> 9 (E), 14 -> 0 aux sept dixiemes de la hauteur (I)\nD_MOBILE = dict(")
rem("cote * v * z) * (tr - tl) / 2 - dv * bb * z, t)      # vers l'arete la section devient une lame a bas rond",
    "0 * v) * (tr - tl) / 2 + cote * np.maximum(v * z * (tr - tl) / 2, z * FAC(bb, dl)) - dv * bb * z, t)      # vers l'arete la section devient une lame a bas rond, fermee par la facette")
rem('L = []; te = s_bf(k)\n', 'L = []; te = s_bf(k); f0, f1 = FACETTE[k]; FAC = lambda b_, x: np.clip(f0 + (f1 - f0) * b_, 0, None) * np.interp(x, [0, .6, 2.2, 4.4, 14, 34, 60], [0, .84, 1.0, 1.06, 1.1, .9, 0]) * np.sqrt(np.clip(1 - (np.clip(b_ - .9, 0, 1) / .1) ** 2, 0, 1))\n')
rem('(15 * np.clip(1 - b / .22, 0, 1) ** 2 if k == "E" else 7 * np.clip(1 - b / .09, 0, 1) ** 2)', '(15 * np.clip(1 - b / .22, 0, 1) ** 2 if k == "E" else (7 if k == "C" else 3) * np.clip(1 - b / .09, 0, 1) ** 2)')
open(f,"w",encoding="utf8",newline="\n").write(s); print("ok")
