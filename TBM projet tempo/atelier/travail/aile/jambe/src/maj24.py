R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
r('''g = "gaine_noire"; q = balaye(_al(tv([(2.86, 0, 13.74), (3.08, .02, 13.62), (3.10, .06, 13.20), (2.60, .14, 12.3), (1.95, .20, 11.4), (1.42, .24, 10.4), (1.22, .24, 9.4)]), 14), .125, 7, g)''',
  '''g = "gaine_noire"; A = _al(tv([(2.86, 0, 13.74), (3.08, .02, 13.62), (3.10, .06, 13.20), (2.60, .14, 12.3), (1.95, .20, 11.4), (1.42, .24, 10.4), (1.22, .24, 9.4)]), 14); q = balaye(A, .125, 7, g)''')
r('''balaye(_al(tv([(1.12, .82, 9.75), (1.16, .74, 10.3), (1.38, .42, 10.9)]), 14), .11, 7, g)''','''balaye(_al(tv([(1.12, .82, 9.75), (1.16, .74, 10.25)]) + [min(np.linspace(a, b, 9)[k] for a, b in zip(A, A[1:]) for k in range(9)) if False else _sur(A, tv([(1.80, .21, 11.15)])[0])], 14), .11, 7, g)''')
r('''def p_verin_faisceau():''','''def _sur(A, p):
    """point de la ligne A le plus proche de p : un fil secondaire y rejoint son faisceau"""
    Q = np.concatenate([np.linspace(a, b, 9) for a, b in zip(A, A[1:])]); return Q[np.linalg.norm(Q - np.asarray(p, float), axis=1).argmin()]


def p_verin_faisceau():''')
r(''' + [min(np.linspace(a, b, 9)[k] for a, b in zip(A, A[1:]) for k in range(9)) if False else _sur(A, tv([(1.80, .21, 11.15)])[0])]''',''' + [_sur(A, tv([(1.80, .21, 11.15)])[0])]''')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
