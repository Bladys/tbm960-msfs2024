"""rempl(fichier, [(ancien, nouveau), ...]) : chaque ancien texte doit etre present exactement une fois."""
import sys, py_compile
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/portes/src/fuselage/"
def rempl(f, L):
    b=open(S+f,"rb").read(); crlf=b.count(b"\r\n")>10; t=b.decode("utf-8").replace("\r\n","\n")
    for i,(a,n) in enumerate(L):
        c=t.count(a)
        if c!=1: raise SystemExit("%s : remplacement %d, texte present %d fois : %s"%(f,i,c,a[:90]))
        t=t.replace(a,n)
    compile(t,f,"exec")
    open(S+f,"wb").write((t.replace("\n","\r\n") if crlf else t).encode("utf-8")); print(f,len(L),"remplacements","crlf" if crlf else "lf")
