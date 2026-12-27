# remplace ou s'arrete, plusieurs fichiers d'un coup : rien n'est ecrit si un seul ancien texte n'est pas trouve exactement une fois
import ch, os, sys, time
def fais(lots, essai=False):
    """lots = {nom de fichier: [(ancien, nouveau) ou (debut, fin, nouveau) : du debut (compris) a la fin (exclue)]}"""
    sortie = {}
    for f, R in lots.items():
        p = ch.W + "aile/" + f; s = open(p, encoding="utf-8", newline="").read(); crlf = "\r\n" in s; t = s.replace("\r\n", "\n")
        for i, r in enumerate(R):
            if len(r) == 2:
                if t.count(r[0]) != 1: sys.exit("%s paire %d : trouve %d fois, rien n'est ecrit\n%s" % (f, i, t.count(r[0]), r[0][:200]))
                t = t.replace(r[0], r[1])
            else:
                if t.count(r[0]) != 1: sys.exit("%s bloc %d : debut trouve %d fois\n%s" % (f, i, t.count(r[0]), r[0][:200]))
                a = t.index(r[0]); b = t.find(r[1], a + 1)
                if b < 0: sys.exit("%s bloc %d : fin introuvable\n%s" % (f, i, r[1][:200]))
                t = t[:a] + r[2] + t[b:]
        compile(t, p, "exec"); sortie[p] = (s, t.replace("\n", "\r\n") if crlf else t)
    if essai: print("essai : tout est trouve"); return
    for p, (s, t) in sortie.items():
        if open(p, encoding="utf-8", newline="").read() != s: sys.exit("le fichier a change pendant le travail : " + p)
        q = p + ".train2_tmp"; open(q, "w", encoding="utf-8", newline="").write(t); os.replace(q, p); print("ecrit", os.path.basename(p), len(lots[os.path.basename(p)]), "remplacements", time.strftime("%H:%M:%S"))
