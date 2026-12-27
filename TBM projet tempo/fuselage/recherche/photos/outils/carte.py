import sys, re, json, collections
m=collections.OrderedDict()
for line in open(sys.argv[1],encoding="utf-8",errors="replace"):
    for t in re.finditer(r"this answer is from (https?://[^\]\s]+)\](.*?)(?=this answer is from|$)",line,re.S):
        u=t.group(1); f=re.search(r"webfetch-(\d+-\w+\.\w+)",t.group(2))
        if f: m.setdefault(u,f.group(1))
pat=re.compile(sys.argv[2],re.I)
for u,f in m.items():
    if pat.search(u): print(f,u)
print(len(m))
