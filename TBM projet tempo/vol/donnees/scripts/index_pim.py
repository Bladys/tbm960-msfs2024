import re,sys
t=open(r'H:/TBM 980/TBM 960/TBM projet tempo/refs/pim_txt.txt',encoding='utf-8',errors='replace').read()
pages=re.split(r'===== pdf page (\d+) =====\n',t)
d={}
for i in range(1,len(pages),2):
    d[int(pages[i])]=pages[i+1]
print(len(d))
for n in sorted(d):
    p=d[n]
    m=re.findall(r'Page (\S+)',p)
    lignes=[l.strip() for l in p.split('\n') if l.strip()]
    lab=m[-1] if m else '?'
    print(n,lab,'|',' / '.join(lignes[:6])[:150])
