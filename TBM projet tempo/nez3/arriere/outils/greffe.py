"""greffe.py <fichier de src> <fichier neuf> : remplace dans src chaque bloc (def ou CONSTANTE) du fichier neuf ; un bloc nouveau est insere juste avant le bloc suivant du fichier neuf qui existe deja. Les autres lignes restent identiques."""
import sys, re
src, neuf = sys.argv[1], sys.argv[2]
def blocs(L):
    """[(nom, debut, fin)] ; fin exclue, sans les lignes vides ni les commentaires de section qui suivent"""
    d = [(i, re.match(r'(?:def (\w+)\(|([A-Z][A-Z_0-9]*) *=)', l)) for i, l in enumerate(L)]; d = [(i, m.group(1) or m.group(2)) for i, m in d if m]; out = []
    haut = [i for i, l in enumerate(L) if l[:1] not in (' ', '\t', '', ')') and l.strip()]
    for i, n in d:
        f = next((h for h in haut if h > i), len(L))
        while f > i + 1 and not L[f - 1].strip(): f -= 1
        out.append((n, i, f))
    return out
A = open(src, encoding='utf-8', newline='').read().split('\n'); N = open(neuf, encoding='utf-8').read().replace('\r\n', '\n').split('\n'); bn = blocs(N); attente = []
for n, i, f in bn:
    t = N[i:f]; ba = {q: (a, b) for q, a, b in blocs(A)}
    if n in ba:
        a, b = ba[n]; pre = []
        for m, u in attente: pre += u + (['', ''] if u[0].startswith('def') else [])
        A[a:b] = pre + t; attente = []; print('remplace', n, '(%d -> %d lignes)' % (b - a, len(t)), '+'.join(m for m, _ in [] ) )
    else: attente.append((n, t)); print('nouveau', n)
assert not attente, 'blocs nouveaux sans ancre : ' + str([m for m, _ in attente])
open(src, 'w', encoding='utf-8', newline='').write('\n'.join(A))
