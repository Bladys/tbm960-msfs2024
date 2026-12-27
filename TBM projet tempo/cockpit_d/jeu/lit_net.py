import csv,sys
L=list(csv.reader(open(sys.argv[1],encoding='utf-8',errors='replace'),delimiter=';'))
h=L[0];skip=('RPM','ITT','TORQUE','FUEL','OIL','TIME','N1','NG','BUS','BATT','AMP','VOLT','TEMP','PRESS','QUANT','WEIGHT')
R=[r for r in L[1:] if len(r)==len(h)]
def f(x):
    try:return float(x)
    except:return None
for i,n in enumerate(h):
    if i==0: continue
    p=f(R[0][i]);c=[]
    for r in R:
        v=f(r[i])
        if v is not None and p is not None and abs(v-p)>max(.02,abs(p)*.004): c.append((r[0],p,v));p=v
    if c and len(c)<14: print(n.strip()[:44],' '.join(f"{t}s:{a:g}>{b:g}" for t,a,b in c))
    elif c: print(n.strip()[:44],len(c),'changements',f"{c[0][1]:g}>{c[-1][2]:g}")
