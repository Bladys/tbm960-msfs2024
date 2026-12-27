# Liste les mots d'une page du PDF avec leur position (points PDF)
import sys, fitz
doc = fitz.open(sys.argv[1]); p = int(sys.argv[2])
pg = doc[p-1]
for w in sorted(pg.get_text("words"), key=lambda w:(round(w[1]/4),w[0])):
    print(f"{w[0]:7.1f} {w[1]:7.1f} {w[2]:7.1f} {w[3]:7.1f}  {w[4]}")
