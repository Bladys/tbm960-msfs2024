"""remplace des fonctions de src par celles du dossier neuf ; les autres lignes restent identiques : python greffe.py fichier_src neuf1.py ..."""
import re, sys
B = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/bati/'
def decoupe(L):
    """liste (nom, debut, fin) des fonctions de premier niveau, sans les lignes vides ou commentaires qui suivent"""
    R = []; i = 0
    while i < len(L):
        m = re.match(r'def (\w+)', L[i])
        if m:
            j = i + 1
            while j < len(L) and (L[j].startswith((' ', '\t')) or not L[j].strip()): j += 1
            while not L[j - 1].strip(): j -= 1
            R.append((m.group(1), i, j)); i = j
        else: i += 1
    return R
f = B + 'src/' + sys.argv[1]; T = open(f, encoding='utf8', newline='').read(); crlf = '\r\n' in T; L = T.replace('\r\n', '\n').split('\n')
for n in sys.argv[2:]:
    N = open(B + 'neuf/' + n, encoding='utf8').read().split('\n')
    for nom, a, b in decoupe(N):
        d = {x: (i, j) for x, i, j in decoupe(L)}; txt = N[a:b]
        if nom in d: i, j = d[nom]; L[i:j] = txt; print('remplace', nom, j - i, '->', b - a)
        else:
            av = next(l[8:].strip() for l in N if l.startswith('#AVANT ' ) and l.split()[1] == nom) if any(l.startswith('#AVANT ' + nom) for l in N) else None
            c = next(l.split()[2] for l in N if l.startswith('#AVANT ' + nom)); i = d[c][0]; L[i:i] = txt + ['', '']; print('ajoute', nom, 'avant', c)
T = '\n'.join(L); T = T.replace('\n', '\r\n') if crlf else T
open(f, 'w', encoding='utf8', newline='').write(T)
