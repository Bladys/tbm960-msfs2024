# Relit les releves du collegue (resume_collegue_17h52.txt), ajoute Ng corrige, regime estime et angle de pale, ajuste la loi de couple. Leger : quelques secondes.
import re, sys, json, os
import numpy as np
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, D + '/scripts')
L = open(D + '/resume_collegue_17h52.txt', encoding='utf-8').read().split('\n')
def ligne(deb): return next(l for l in L if deb in l)
NUM = re.compile(r'[-+]?\d[\d\u202f\u00a0 ]*(?:[,.]\d+)?')
def nb(s):
    """texte -> (nombre ou None, remarque)"""
    s = s.replace('**', '').strip(); q = []
    if s in ('', '–', '-'): return None, None
    if '~' in s or '≈' in s: q.append('approché')
    if '?' in s: q.append('douteux')
    if 'pic' in s: q.append('pic')
    m = re.match(r'^(\d+)–(\d+)$', s.replace('~', '').replace('≈', '').strip())
    if m: return (float(m[1]) + float(m[2])) / 2, 'intervalle ' + s
    m = NUM.search(s.replace('~', '').replace('≈', ''))
    if not m: return None, s[:60]
    v = float(re.sub(r'[\s\u202f\u00a0]', '', m[0]).replace(',', '.'))
    return v, (', '.join(q) or None)
def serie(txt, cols, chrono=False):
    out = []
    for p in txt.split(' | '):
        p = p.replace('**toucher**', '').split(' → ')[0].strip(); c = [x.strip() for x in p.split(';')]
        d = dict(video_s=nb(c[0])[0]); r = []
        rest = c[1:]
        if chrono:
            if rest and (re.match(r'^\d\d:\d\d$', rest[0]) or rest[0] == '–'):
                d['chrono_s'] = int(rest[0][3:]) if ':' in rest[0] else None; rest = rest[1:]
            else: d['chrono_s'] = None
        for k in cols: d[k] = None
        if chrono and len(rest) == 3 and 'cadran' not in p: rest = [rest[0], rest[1], '–', rest[2]]      # TRQ ; Ng ; Np (ITT masque)
        elif chrono and len(rest) == 4 and nb(rest[2])[0] and nb(rest[2])[0] < 500 and nb(rest[3])[0] and nb(rest[3])[0] < 200 and nb(rest[1])[0] > 57: rest = [rest[0], rest[1], '–', rest[2], rest[3]]
        for k, x in zip(cols, rest):
            v, q = nb(x); d[k] = v
            if q: r.append(k + ' : ' + q)
        d['remarque'] = ' ; '.join(r) or None
        if d['video_s'] is not None: out.append(d)
    return out
C = ['couple_pct', 'ng_pct', 'itt_c', 'np_affiche', 'huile_psi']
i = next(k for k, l in enumerate(L) if l.startswith('228;')); v1d = serie(L[i], C, True)
v1p = serie(ligne('**Mise en puissance**').split(': ', 1)[1], ['couple_pct', 'ng_pct', 'itt_c', 'np_affiche'])
v1r = serie(ligne("**Réduction à l'arrondi**").split(': ', 1)[1], ['couple_pct', 'ng_pct', 'itt_c', 'np_affiche'])
v4d = serie(ligne('**Second démarrage**').split(') : ', 1)[1], C, True)
v4a = serie(ligne('**Arrêt moteur**').split(') : ', 1)[1], C)
def paires(txt):
    o = []
    for p in txt.split(' | '):
        m = re.match(r"^\s*(≤|≥|~)?\s*([\d,]+)(?: s)?\s+(~)?([\d\u202f\u00a0 ]+(?:,\d+)?)", p.replace('≈ ', '').replace('°', ''))
        if m: o.append((float(m[2].replace(',', '.')), float(re.sub(r'[\s\u202f\u00a0]', '', m[4]).replace(',', '.'))))
    return o
v2 = paires(ligne('- Np (passage des pales').split(') : ', 1)[1].split(' (260')[0])
v3 = paires(ligne('**Np au démarrage**').split(') : ', 1)[1])
v3b = paires(ligne('**Calage pendant la sortie du drapeau**').split(') : ', 1)[1].split(' → ')[0])
v3a = paires(ligne('**Arrêt, hélice en drapeau**').split(' : ', 1)[1])
v4n = paires(ligne('**Np réel par les pales**').split(' : ', 1)[1])
print('lignes', dict(v1_demarrage=len(v1d), v1_puissance=len(v1p), v1_reduction=len(v1r), v4_demarrage=len(v4d), v4_arret=len(v4a), v2=len(v2), v3=len(v3), v3_calage=len(v3b), v3_arret=len(v3a), v4_pales=len(v4n)))
if __name__ == '__main__' and '-v' in sys.argv:
    for n, s in (('v1d', v1d), ('v1p', v1p), ('v1r', v1r), ('v4d', v4d), ('v4a', v4a)):
        print(n); [print('  ', list(x.values())) for x in s]
    print(v2); print(v3); print(v3b); print(v3a); print(v4n)
