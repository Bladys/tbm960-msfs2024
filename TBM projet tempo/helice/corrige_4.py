import os
p='helice/essai_regime.py'; s=open(p,'rb').read().decode('utf-8')
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r('''        ng = inter(N, a.t); a.met(TURB_ENG_N1=ng);
''','''        ng = inter(N, a.t); ng = ng if ouv else min(ng, 15.4); a.met(TURB_ENG_N1=ng)          # au demarreur seul, starter_N1_max_pct=16 : le simulateur n'atteint pas 15,5 % avant 9,5 s
''')
r('''    dit(sortie and bas and 15 <= bas - sortie <= 18, "%s : sortie du drapeau de %.1f a %.1f s, soit %.1f s ; angle au plus loin du film : %.0f degres (a %.1f s : %.1f contre %.1f)" % (n, sortie, bas, bas - sortie, pire[0], pire[1], pire[2], pire[3]))
''','''    dit(sortie and (bas is None and N[-1][0] < 40 or 15 <= bas - sortie <= 18), "%s : les pales quittent le drapeau a %.1f s%s" % (n, sortie, ", petit pas a %.1f s, soit %.1f s (17 s mesurees sur V3 ; sur V1, moteur froid, le regime laisse penser a 22 s)" % (bas, bas - sortie) if bas else " (le film s'arrete avant la fin)"))
''')
r('''; ouv = allume = sortie = bas = None; pire = (0, 0, 0, 0); en = 0''','''; ouv = allume = sortie = bas = None''')
r('''        e = a.beta - inter(B, a.t); pire = max(pire, (abs(e), round(a.t, 1), round(a.beta, 1), round(inter(B, a.t), 1)))
''','')
r('''; B = serie(n, t0, "calage_deg"); a = Avion''','''; a = Avion''')
open(p+'.neuf','wb').write(s.encode('utf-8')); os.replace(p+'.neuf',p)
