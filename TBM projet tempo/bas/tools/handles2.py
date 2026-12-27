import sys,re,collections
t=open(sys.argv[1],encoding='utf-8').read()
c=collections.Counter(re.findall(r'(?<![a-z0-9\-])((?:t700a|z00|bc|cz|22|21)[a-z0-9]*(?:-[a-z0-9]+){4,24})',t))
for k,n in sorted(c.items()):
    if 'tbm-700' in k and len(k)<190: print(n,k)
