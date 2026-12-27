"""rempl.py : remplacement exact dans un bloc ; from rempl import rempl"""
B = "blocs/"
def rempl(f, L):
    t = open(B + f, encoding="utf8").read()
    for a, b in L:
        n = t.count(a)
        if n != 1: raise SystemExit("%s : %d fois : %s" % (f, n, a[:90]))
        t = t.replace(a, b)
    compile(t, f, "exec"); open(B + f, "w", encoding="utf8", newline="\n").write(t)
