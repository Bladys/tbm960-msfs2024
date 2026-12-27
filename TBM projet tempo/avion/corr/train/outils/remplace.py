# remplace un texte present exactement une fois ; garde les fins de ligne
import sys
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/"


def remplace(f, paires):
    t = open(S + f, "rb").read().decode("utf-8"); crlf = "\r\n" in t
    for a, b in paires:
        if crlf: a, b = a.replace("\n", "\r\n"), b.replace("\n", "\r\n")
        n = t.count(a); assert n == 1, (f, n, a[:90]); t = t.replace(a, b)
    compile(t, f, "exec"); open(S + f, "wb").write(t.encode("utf-8")); print("ecrit", f, len(paires), "crlf" if crlf else "lf")
