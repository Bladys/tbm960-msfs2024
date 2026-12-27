import sys
sys.path.append(r"C:\Users\Rays\AppData\Roaming\Python\Python315\site-packages")
import pymupdf, os, glob, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
for f in sorted(glob.glob(sys.argv[1])):
    try:
        d = pymupdf.open(f)
    except Exception as e:
        print(os.path.basename(f), "ERR", e)
        continue
    m = d.metadata or {}
    t = ""
    for i in range(min(3, len(d))):
        t += d[i].get_text().strip().replace("\n", " / ")[:200] + " || "
    print(os.path.basename(f), "|", len(d), "pages |", m.get("title"), "|", m.get("creationDate"), "|", m.get("modDate"))
    print("   ", t[:400])
