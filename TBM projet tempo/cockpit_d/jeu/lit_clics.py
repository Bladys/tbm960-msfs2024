# Affiche dans l'ordre chaque changement de valeur d'un enregistrement de Suivi.exe
import sys, csv
f = sys.argv[1]; seuil = float(sys.argv[2]) if len(sys.argv) > 2 else 1e-6
muets = [m for m in (sys.argv[3].split(',') if len(sys.argv) > 3 else []) if m]
L = list(csv.reader(open(f, encoding='utf-8', errors='replace'), delimiter=';'))
if len(L[0]) < 2: L = list(csv.reader(open(f, encoding='utf-8', errors='replace')))
H = L[0]; avant = None; print(len(L) - 1, 'lignes ;', H[0], '... fin a', L[-1][0])
def v(x):
    try: return float(x.replace(',', '.'))
    except ValueError: return None
for l in L[1:]:
    if len(l) != len(H): continue
    x = [v(a) for a in l]
    if avant:
        c = ['%s %g > %g' % (H[i][:44], avant[i], x[i]) for i in range(1, len(H)) if x[i] is not None and avant[i] is not None and abs(x[i] - avant[i]) > seuil and not any(m in H[i] for m in muets)]
        if c: print('%7.2f s  ' % x[0] + ' | '.join(c))
    avant = x
