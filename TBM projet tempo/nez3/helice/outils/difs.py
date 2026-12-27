import os, difflib, sys
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/"; a,b=S+"base/",S+"helice/src/"
FA,FB=set(os.listdir(a)),set(os.listdir(b)); print("en plus",sorted(FB-FA),"en moins",sorted(FA-FB))
for f in sorted(FA&FB):
    if os.path.isdir(a+f): continue
    x,y=open(a+f,"rb").read(),open(b+f,"rb").read()
    if x==y: continue
    X,Y=[z.decode("utf-8").replace("\r\n","\n").split("\n") for z in (x,y)]
    d=[l for l in difflib.unified_diff(X,Y,lineterm="",n=0) if l[:1] in "+-" and l[:3] not in ("+++","---")]
    print("MODIFIE",f,"-%d +%d"%(sum(l[0]=="-" for l in d),sum(l[0]=="+" for l in d)),"CRLF",x.count(b"\r\n")>0,y.count(b"\r\n")>0,"melange",y.count(b"\r\n") not in (0,y.count(b"\n")))
    if len(sys.argv)>1 and f in sys.argv[1:]: print("\n".join("   "+l[:300] for l in d))
