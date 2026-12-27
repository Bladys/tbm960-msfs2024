"""Rebuild table rows from word positions in a PDF.
usage: python -I scripts/rows.py <pdf> [regex] [ytol]
Prints page number, y position and the words of each visual row (columns split by large gaps).
"""
import re
import site
import sys

sys.path.append(site.getusersitepackages())
import fitz  # PyMuPDF

pdf = sys.argv[1]
rx = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 and sys.argv[2] else None
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0

doc = fitz.open(pdf)
for pno, page in enumerate(doc, 1):
    # apply the page rotation so that rows come out horizontal
    m = page.rotation_matrix
    words = []
    for w in page.get_text("words"):
        r = fitz.Rect(w[:4]) * m
        words.append((r.x0, r.y0, r.x1, r.y1, w[4]))
    words.sort(key=lambda t: ((t[1] + t[3]) / 2, t[0]))
    rows, cur, cy = [], [], None
    for w in words:
        y = (w[1] + w[3]) / 2
        if cy is None or abs(y - cy) <= tol:
            cur.append(w)
            cy = y if cy is None else (cy * (len(cur) - 1) + y) / len(cur)
        else:
            rows.append((cy, cur))
            cur, cy = [w], y
    if cur:
        rows.append((cy, cur))
    for y, ws in rows:
        ws.sort(key=lambda t: t[0])
        out, last = "", None
        for w in ws:
            if last is not None:
                out += "  |  " if w[0] - last > 9 else " "
            out += w[4]
            last = w[2]
        if rx is None or rx.search(out):
            print(f"p{pno} y{y:6.1f}  {out}")
