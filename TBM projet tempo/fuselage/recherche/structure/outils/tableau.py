# reconstitue les lignes d'un tableau PDF a partir des coordonnees des mots
import sys, warnings
warnings.filterwarnings("ignore")
import fitz
src, a, b, dst = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
d = fitz.open(src)
with open(dst, "w", encoding="utf-8") as f:
    for i in range(a-1, b):
        p = d[i]
        w = sorted(p.get_text("words"), key=lambda t: (round((t[1]+t[3])/2/3), t[0]))
        f.write(f"\n===== pdf page {i+1} =====\n")
        cur, y0 = [], None
        for t in w:
            y = (t[1]+t[3])/2
            if y0 is None or abs(y-y0) > 4:
                if cur: f.write(" ".join(cur)+"\n")
                cur, y0 = [], y
                xp = 0
            if cur and t[0]-xp > 14: cur.append("|")
            cur.append(t[4]); xp = t[2]
        if cur: f.write(" ".join(cur)+"\n")
print(len(d))
