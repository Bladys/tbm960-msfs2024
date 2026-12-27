import sys,re,collections
t=open(sys.argv[1],encoding='utf-8').read()
h=collections.Counter(re.findall(r'products/([a-z0-9][a-z0-9\-]{12,160})',t))
for k,n in sorted(h.items()):
    if re.search(r'nose|steer|shimmy|gear|strut|mount|22553|2131|2255|2260|cz|t700a3',k): print(n,k)
