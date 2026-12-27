R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
i=s.index("def _monte(f):"); j=s.index("def _descend(f, k, h0, l):")
s=s[:i]+'''def _monte(f):
    """le ressaut du manchon ne reste pas a la meme hauteur : devant, il monte rejoindre l'arete du flasque [M] photo Daher b"""
    X, Y = np.array([(0, 0)] + [(d, h - 4.50) for d, h in CRETE[:5]]).T
    return lambda Q: f(np.column_stack([Q[:, 0], Q[:, 1] - _pas((Q[:, 1] - 2.2) / 2) * (1 - _pas((Q[:, 1] - 5.3) / 1.8)) * np.interp(Q[:, 2], X, Y), Q[:, 2]])) * .9


'''+s[j:]
i=s.index("prisme(adouci([(-1.15, 11.45)"); j=s.index("PDH, .88, 1.46, .12)",i)
s=s[:i]+"prisme(adouci([(-1.15, 10.2), (-1.72, 10.75), (-2.05, 12.0), (-2.6, 13.5), (-3.2, 14.45), (-3.2, 16.15), (-2.62, 16.85), (-2.15, 17.7), (-1.80, HF), (-1.15, HF)], [0, .8, 1.5, 1.2, .3, .3, .9, .8, 0, 0], 20), "+s[j:]
r('(.79, .88), (.79, r)], 28, "inox").T(M)','(.79, .88), (.79, r)], 28, "inox", ferme=True).T(M)')
r("E_VALVE, E_BOUCHON, E_PLAQUE = 11.72, 10.48, 12.17","E_VALVE, E_BOUCHON, E_PLAQUE = 11.72, 10.48, 12.10"); r("np.cross(UY, _nc), 1.32, .88,","np.cross(UY, _nc), 1.26, .82,")
r("derriere, le cordon du bas plonge sous le bossage et celui du haut se releve un peu [M] photo AVEX arriere","derriere, le cordon du bas plonge sous le bossage [M] photos Daher b (silhouette) et AVEX arriere, et celui du haut se releve un peu [P] AVEX")
open(F,'w',encoding='utf-8',newline='\n').write(s)
F=R0+'dessins_aile_jambe.py'; s=open(F,encoding='utf-8').read()
r("l, h, R = 1.32, .88, 2.17","l, h, R = 1.26, .82, 2.17"); r('((.22, "P/N"), (.37, "S/N"), (.52, "AMDT"), (.67, "CTRL"))','((.21, "P/N"), (.34, "S/N"), (.47, "AMDT"), (.60, "CTRL"))')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
