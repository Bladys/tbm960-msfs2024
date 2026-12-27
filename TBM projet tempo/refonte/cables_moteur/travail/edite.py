"""edite.py : remplacements exacts dans mes fichiers neuf_*.py ; importe ch(f, [(ancien, nouveau)])"""
W = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cables_moteur/travail/"
def ch(f, L):
    t = open(W + f, encoding="utf-8").read()
    for v, w in L:
        assert t.count(v) == 1, (f, t.count(v), v[:120]); t = t.replace(v, w)
    open(W + f, "w", encoding="utf-8", newline="\n").write(t)
def fonction(f, nom, texte):
    """remplace la definition entiere d'une fonction de premier niveau"""
    t = open(W + f, encoding="utf-8").read(); i = t.index("def %s(" % nom); j = i + 1
    while True:
        j = t.index("\n", j) + 1
        if j >= len(t) or (t[j] not in " \t\n#" and not t[j:j+1].isspace()): break
        if t[j] == "#": break
    t = t[:i] + texte.strip("\n") + "\n\n\n" + t[j:].lstrip("\n"); open(W + f, "w", encoding="utf-8", newline="\n").write(t)
