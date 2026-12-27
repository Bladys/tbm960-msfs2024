# Contrôle indépendant : chaque valeur des tableaux de donnees_vol.json est recherchée dans le texte de sa page du PDF.
# Il prouve la présence sur la page, pas la bonne case ; la case est contrôlée par les coordonnées, le calcul KIAS/KTAS et les images.
import json,re,warnings; warnings.filterwarnings('ignore')
import pymupdf
from collections import Counter
J=json.load(open('donnees_vol.json',encoding='utf8'))
d=pymupdf.open('H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf'); C={}
def jetons(p):
    if p not in C: C[p]=set(re.sub(r'(?<=\d),(?=\d{3}\b)','',d[p-1].get_text()).split())
    return C[p]
n=Counter(); vides=0
def v(nom,pages,*s):
    global vides
    t=set().union(*(jetons(p) for p in pages))
    for x in s:
        if x is None: vides+=1; continue
        n[nom]+=1
        # le manuel écrit 04:15 pour 4:15 et 12 pour 12.0
        y=str(x); e={y,'0'+y} if ':' in y else {y,y[:-2]} if y.endswith('.0') else {y}
        if not e&t: n['ABSENT']+=1; print('ABSENT',nom,pages,x)
T=Counter()
for t in J['decollage']['tableaux']:
    T[t['page_pdf']]+=1
    for L in t['par_ecart_isa_c'].values():
        for l in L: v('décollage',[t['page_pdf']],*l[2:4])
for t in J['atterrissage']['tableaux']:
    T[t['page_pdf']]+=1
    for L in t['par_ecart_isa_c'].values():
        for l in L: v('atterrissage',[t['page_pdf']],*l[1:3])
for t in J['taux_de_montee']:
    T[t['page_pdf']]+=1
    for m in t['masses']:
        for L in m['par_ecart_isa_c'].values():
            for l in L: v('taux de montée',[t['page_pdf']],l[1])
for t in J['montee_temps_carburant_distance']:
    T[t['page_pdf']]+=1
    for m in t['masses']:
        for l in m['lignes']: v('montée',[t['page_pdf']],l[1],f'{l[2]:.1f}',l[3])
for t in J['croisiere']['tableaux']:
    T[t['page_pdf']]+=1
    for l in t['lignes']: v('croisière',[t['page_pdf']],l[1],l[2],f'{l[3]:.1f}',*l[4:])
t=J['descente']; T[t['page_pdf']]+=1
for l in t['lignes']: v('descente',[t['page_pdf']],l[1],f'{l[2]:.1f}',l[3],l[4],f'{l[5]:.1f}',l[6],l[7],f'{l[8]:.1f}',l[9])
t=J['attente']; T[t['page_pdf']]+=1
for l in t['lignes']: v('attente',[t['page_pdf']],f'{l[2]:.1f}',f'{l[4]:.1f}')
for t in J['couple_maximal']:
    for x in t['tableaux']: T[x]+=1
    for fl,o in t['par_niveau_et_oat_c'].items(): v('couple',t['pages_pdf'],*o.values())
print(dict(n),'; cases vides',vides,'; tableaux',sum(T.values()),'; total',sum(k for a,k in n.items() if a!='ABSENT'))
