"""lit_vol.py vol.csv [pas] : une ligne toutes les <pas> secondes"""
import sys,csv
L=[l for l in open(sys.argv[1],encoding='utf-8',errors='replace') if not l.startswith('#')]
sep=';' if L[0].count(';')>L[0].count(',') else ','
R=list(csv.reader(L,delimiter=sep)); h=R[0]; print(' | '.join(x[:12] for x in h)); d=-1e9; pas=float(sys.argv[2]) if len(sys.argv)>2 else 3
for r in R[1:]:
    try: t=float(r[0].replace(',','.'))
    except: continue
    if t-d>=pas:
        d=t; print(' | '.join(x[:8] for x in r))
