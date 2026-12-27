# remplace des fonctions entieres dans le module : maj.py fichier_des_nouvelles_fonctions
import re, sys
F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_roue_princ.py'
def blocs(s):
    """decoupe en blocs de premier niveau : [(nom ou None, texte)]"""
    L=s.split('\n'); B=[]; cur=[]
    for l in L:
        if l and l[0] not in ' \t)' and not l.startswith(('#',)) and cur and not (cur and cur[-1].startswith('@')): B.append(cur); cur=[l]
        elif l.startswith('#') and cur: B.append(cur); cur=[l]
        else: cur.append(l)
    B.append(cur); return B
def nom(b):
    m=re.match(r'(?:def|class)\s+(\w+)|^([A-Za-z_]\w*(?:\s*,\s*\w+)*)\s*=',b[0]); return None if not m else (m.group(1) or m.group(2).replace(' ',''))
s=open(F,encoding='utf-8').read(); B=blocs(s); N=blocs(open(sys.argv[1],encoding='utf-8').read().strip('\n'))
idx={nom(b):i for i,b in enumerate(B) if nom(b)}
for b in N:
    n=nom(b)
    if n is None: continue
    while b and not b[-1].strip(): b.pop()
    if n in idx:
        old=B[idx[n]]; k=0
        while old and not old[-1].strip(): old.pop(); k+=1
        B[idx[n]]=b+['']*k; print('remplace',n)
    else: print('ABSENT',n)
t='\n'.join('\n'.join(b) for b in B); open(F,'w',encoding='utf-8',newline='\n').write(t); compile(t,F,'exec'); print(len(s),len(t))
