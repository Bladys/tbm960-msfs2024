"""tables_couple.py : couple (%) des programmes de l'automanette, lu dans le manuel du TBM 960 (tables 5.8.x et 5.11.x).
   Grille commune : altitude-pression x ecart a l'ISA. Ecrit greffons/src/54_tables_couple.js"""
import pymupdf, re, json, sys
B = 'H:/TBM 980/TBM 960/TBM projet tempo/'
D = pymupdf.open(B + 'refs/pim960/pim960.pdf')
ALT = [0, 5000, 10000, 15000, 18000] + list(range(20000, 32000, 1000)); ECART = [-20, -10, -5, 0, 5, 10, 20]
isa = lambda a: 15 - 1.98 * a / 1000
defauts = []
def lignes(n):
    L = {}
    for x0, y0, x1, y1, w, *_ in D[n - 1].get_text('words'):
        y = (y0 + y1) / 2; k = next((k for k in L if abs(k - y) < 2.5), y); L.setdefault(k, []).append(((x0 + x1) / 2, w))
    return [sorted(L[k]) for k in sorted(L)]
def perf(p0):                                    # sept pages de suite : ISA - 20 ... + 20
    T = []
    for j in range(7):
        col = []
        for l in lignes(p0 + j):
            s = [w for _, w in l]
            if len(s) == 12 and (s[0] == 'SL' or re.fullmatch(r'\d+,000', s[0])):
                a = 0 if s[0] == 'SL' else int(s[0].replace(',', '')); t = int(s[1].replace('\u2212', '-')); q = int(s[2])
                if abs(t - (isa(a) + ECART[j])) > 1.6: defauts.append(('temperature', p0 + j, a, t))
                col.append((a, q))
        if [a for a, _ in col] != ALT: defauts.append(('altitudes', p0 + j, [a for a, _ in col]))
        T.append([q for _, q in col])
    return [[T[j][i] for j in range(7)] for i in range(len(ALT))]
def montee(pages):
    C = {}                                       # FL -> {OAT: couple}
    for n in pages:
        col = None
        for l in lignes(n):
            s = [w for _, w in l]
            if len(s) >= 8 and all(re.fullmatch(r'\d{3}', w) for w in s) and int(s[1]) - int(s[0]) == 10: col = [(x, int(w)) for x, w in l]; continue
            if col and re.fullmatch(r'-?\d{1,2}', s[0]) and l[0][0] < col[0][0] - 12 and all(re.fullmatch(r'\d{2,3}', w) for w in s[1:]):
                for x, w in l[1:]:
                    d, f = min((abs(x - c), f) for c, f in col)
                    if d > 9: defauts.append(('colonne', n, w, x)); continue
                    C.setdefault(f, {})[int(s[0])] = int(w)
    return C
def grille(C, nom):
    G = []
    for a in ALT:
        f = a // 100
        if f < 100: G.append([100] * 7); continue       # tables a partir du FL100
        if f not in C: f = min(C, key=lambda k: abs(k - f)); defauts.append(('niveau absent', nom, a, f))
        P = sorted(C[f].items()); r = []
        for a_, b_ in zip(P, P[1:]):
            if b_[1] > a_[1]: defauts.append(('couple qui remonte', nom, f, a_, b_))
        for e in ECART:
            t = isa(a) + e
            if t <= P[0][0]: q = min(100, P[0][1] + (P[0][0] - t) * 2.6) if P[0][1] < 100 else 100
            elif t >= P[-1][0]:
                q = P[-1][1] - 2.3 * (t - P[-1][0])
                if t - P[-1][0] > 3: defauts.append(('au-dela de la table', nom, f, round(t), P[-1][0]))
            else: q = next(p[1] + (s[1] - p[1]) * (t - p[0]) / (s[0] - p[0]) for p, s in zip(P, P[1:]) if t <= s[0])
            r.append(round(q))
        G.append(r)
    return G
R = {'alt': ALT, 'ecart': ECART, 'MXCR': perf(502), 'MXCR_S': perf(516), 'RCR': perf(532), 'LRCR': perf(548)}
for k, p in {'MXCL124': range(428, 432), 'MXCL124_S': range(436, 440), 'MXCL170': range(445, 449), 'MXCL170_S': range(453, 457)}.items(): R[k] = grille(montee(p), k)
for k in R:
    if k in ('alt', 'ecart'): continue
    for i, l in enumerate(R[k]):
        if len(l) != 7 or not all(20 <= q <= 100 for q in l): defauts.append(('valeur', k, ALT[i], l))
print('defauts :', len(defauts)); [print('  ', d) for d in defauts[:25]]
i28 = ALT.index(28000); i26 = ALT.index(26000)
print('controles du manuel : MXCR FL280 ISA', R['MXCR'][i28][3], '(98) ; RCR', R['RCR'][i28][3], '(84) ; LRCR', R['LRCR'][i28][3], '(46) ; separateur', R['MXCR_S'][i28][3], '(64)')
C = montee(range(428, 432)); print('montee 124 kt FL260, -22 C :', C.get(260, {}).get(-22), '(82, exemple p426) ; niveaux', len(C), '; cases', sum(map(len, C.values())))
for k in ('MXCL124', 'MXCL170', 'MXCL124_S', 'RCR'): print(k, [R[k][i][3] for i in range(len(ALT))])
if '--ecrit' in sys.argv:
    open(B + 'cockpit_d/g3000/greffons/src/54_tables_couple.js', 'w', encoding='utf8', newline='\n').write(
        "/* 54_tables_couple.js : ecrit par outils/tables_couple.py. Couple en % des programmes de puissance du manuel (p428 a p554) :\n   MXCR, RCR, LRCR en croisiere, MXCL en montee a 124 kt et a 170 kt ; _S : separateur sorti. Lignes : alt ; colonnes : ecart a l'ISA */\nG.COUPLES = " + json.dumps(R, separators=(',', ':')) + ";\n"); print('ecrit')
