R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
r('''    def a(nom, p, g, lib, ref, ecl, T=None, **k): L_.append(dict(p=p if hasattr(p, "data") else propre(p).T(MJ if T is None else T), nom=''','''    def a(nom, p, g, lib, ref, ecl, T=None, **k):
        q = p if hasattr(p, "data") else propre(p).T(MJ if T is None else T)
        if getattr(p, "sens", False): garde_sens(q)                 # nappe ouverte : elle garde ses faces vers l'exterieur, le simulateur ne dessine que celles-la
        L_.append(dict(p=q, nom=''')
r('return _rev([(L[0], R), (L[1], R)], n, fin, ang0=a - t, tour=2 * t).T(M)','return garde_sens(_rev([(L[0], R), (L[1], R)], n, fin, ang0=a - t, tour=2 * t).T(M))')
i=s.index('def p_verin_corps():'); j=s.index('    return q\n',i); s=s[:j]+'    return garde_sens(q)\n'+s[j+len('    return q\n'):]
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
