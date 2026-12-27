# pim.py 38 51-53 ... : texte des pages du manuel (numeros de page du PDF), lignes vides et pieds de page retires
import re,sys
t=open('H:/TBM 980/TBM 960/TBM projet tempo/refs/pim_txt.txt',encoding='utf-8',errors='replace').read()
P={int(m.group(1)):(m.end(),0) for m in re.finditer(r'===== pdf page (\d+) =====',t)}
K=sorted(P); fin={k:(t.rfind('=====',0,P[K[i+1]][0]-10) if i+1<len(K) else len(t)) for i,k in enumerate(K)}
for a in sys.argv[1:]:
    u,v=(a.split('-')+[a])[:2] if '-' in a else (a,a)
    for n in range(int(u),int(v)+1):
        if n not in P: continue
        s=t[P[n][0]:]; e=re.search(r'\n===== pdf page',s); s=s[:e.start()] if e else s
        L=[l.strip() for l in s.split('\n')]; L=[l for l in L if l and not re.match(r'(PIM TBM 960 - Ed|Rev\. \d|PIM - DO NOT|Page \d|Pilot.s Information|Intentionally)',l)]
        print('\n#### p%d'%n); print('\n'.join(L))
