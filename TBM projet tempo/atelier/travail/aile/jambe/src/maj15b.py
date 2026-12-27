R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
r("def bloc_dore(C, u0, u1, h2, d2, trou=None, patte=None):","def bloc_dore(C, u0, u1, h2, d2, trou=None, patte=None, axe=None):")
r("patte = (u, demi-epaisseur) : aminci a partir de u\"\"\"","patte = (u, demi-epaisseur) : aminci a partir de u ; axe : centre de la bague noire s'il differe du bloc\"\"\"")
r('(u0 + .03, .52), (u0 + .03, 0)], y, z, 24, "noir_satin")','(u0 + .03, .52), (u0 + .03, 0)], *((y, z) if axe is None else axe[1:]), 24, "noir_satin")')
r('BF[0] + .43, .37, .27, (BF[0], 0, .19), (2.09, .145))','BF[0] + .43, .37, .25, (BF[0], 0, .19), (2.09, .145), H0)')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
