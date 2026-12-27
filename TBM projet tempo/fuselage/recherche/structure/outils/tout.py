# extrait le texte de tous les PDF gardes par WebFetch, sans retraiter ceux deja faits
import sys, os, glob, warnings
warnings.filterwarnings("ignore")
import fitz
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for p in sorted(glob.glob(os.path.join(src, "webfetch-*.pdf")), key=os.path.getmtime):
    b = os.path.splitext(os.path.basename(p))[0]
    t = os.path.join(dst, b + ".txt")
    neuf = not os.path.exists(t)
    try:
        d = fitz.open(p)
    except Exception as e:
        print("ERREUR", b, e); continue
    if neuf:
        with open(t, "w", encoding="utf-8") as f:
            for i, pg in enumerate(d):
                f.write(f"\n===== pdf page {i+1} =====\n")
                f.write(pg.get_text("text"))
    n = os.path.getsize(t)
    im = sum(len(pg.get_images()) for pg in d) if len(d) < 200 else -1
    print(("NEUF " if neuf else "     ") + b, len(d), "p", n, "car", im, "img |", (d.metadata or {}).get("title"))
