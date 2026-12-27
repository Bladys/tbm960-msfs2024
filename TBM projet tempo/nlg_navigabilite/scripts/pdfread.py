"""Usage:
  python -I pdfread.py text  file.pdf [first] [last]
  python -I pdfread.py grep  file.pdf regex [context_lines]
  python -I pdfread.py render file.pdf page dpi out.png [x0 y0 x1 y1 as fractions]
  python -I pdfread.py info  file.pdf
"""
import re
import site
import sys

sys.path.append(site.getusersitepackages())
import pymupdf

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main():
    mode, path = sys.argv[1], sys.argv[2]
    doc = pymupdf.open(path)
    if mode == "info":
        print("pages", len(doc), doc.metadata)
        for i, p in enumerate(doc, 1):
            print(i, "chars", len(p.get_text()), "images", len(p.get_images()), "rect", tuple(round(v) for v in p.rect))
    elif mode == "text":
        a = int(sys.argv[3]) if len(sys.argv) > 3 else 1
        b = int(sys.argv[4]) if len(sys.argv) > 4 else len(doc)
        for i in range(a, min(b, len(doc)) + 1):
            print(f"\n===== PAGE {i} =====")
            print(doc[i - 1].get_text(sort=True))
    elif mode == "grep":
        rx = re.compile(sys.argv[3], re.I)
        ctx = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        for i, p in enumerate(doc, 1):
            lines = p.get_text(sort=True).splitlines()
            for n, l in enumerate(lines):
                if rx.search(l):
                    print(f"--- p{i} l{n}")
                    print("\n".join(lines[max(0, n - ctx): n + ctx + 1]))
    elif mode == "render":
        page, dpi, out = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        p = doc[page - 1]
        clip = None
        if len(sys.argv) > 9:
            f = [float(v) for v in sys.argv[6:10]]
            r = p.rect
            clip = pymupdf.Rect(r.x0 + f[0] * r.width, r.y0 + f[1] * r.height,
                                r.x0 + f[2] * r.width, r.y0 + f[3] * r.height)
        pix = p.get_pixmap(dpi=dpi, clip=clip)
        pix.save(out)
        print("saved", out, pix.width, pix.height)


main()
