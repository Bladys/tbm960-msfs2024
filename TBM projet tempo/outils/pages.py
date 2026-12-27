import sys, pymupdf
doc = pymupdf.open(sys.argv[1])
for a in sys.argv[2:]:
    n = int(a); print(f'===== p{n} ====='); print(doc[n-1].get_text().strip())
