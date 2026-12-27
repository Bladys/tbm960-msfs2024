import sys
import pymupdf as fitz
d=fitz.open(sys.argv[1])
for i in range(int(sys.argv[2]),int(sys.argv[3])+1):
    print('--- 930 pdf',i); print('\n'.join(l for l in d[i-1].get_text().split('\n') if l.strip()))
