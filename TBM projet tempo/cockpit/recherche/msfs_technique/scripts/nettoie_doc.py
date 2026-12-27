import sys,glob,re,os
for f in glob.glob(os.path.join(sys.argv[1],"*.txt")):
    x=open(f,encoding="utf-8").read(); L=x.split("\n"); src=L[0]
    if not src.startswith("SOURCE") or "[PROPRE]" in src: continue
    B=[l for l in L[1:] if l.strip() not in("-","")]
    i=next((k for k,l in enumerate(B) if re.match(r"# ",l)),0)
    j=next((k for k in range(len(B)-1,-1,-1) if B[k].strip()=="Prev"),len(B))
    open(f,"w",encoding="utf-8").write(src+" [PROPRE]\n"+"\n".join(B[i:j]))
