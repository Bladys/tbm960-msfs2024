# remplace.py fichier < couples : lit un fichier JSON [[ancien, nouveau], ...] et refuse si un ancien texte n'est pas trouvé une seule fois
import sys, json
p, c = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))
s = open(p, encoding="utf-8").read()
for a, b in c:
    n = s.count(a)
    if n != 1:
        sys.exit("trouvé %d fois : %s" % (n, a[:90]))
    s = s.replace(a, b)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("remplacé", len(c))
