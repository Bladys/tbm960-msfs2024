"""lit_pages.py 424 425 ... : texte des pages du manuel, une ligne par ligne du tableau (mots ranges par hauteur)"""
import pymupdf, sys
D = pymupdf.open('H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf')
for n in map(int, sys.argv[1:]):
    L = {}
    for x0, y0, x1, y1, w, *_ in D[n - 1].get_text('words'): L.setdefault(round((y0 + y1) / 2 / 4), []).append((x0, w))
    print('=====', n)
    for y in sorted(L): print(' '.join(w for _, w in sorted(L[y])))
