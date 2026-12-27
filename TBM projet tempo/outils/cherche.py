import sys, re, pymupdf as fitz
doc = fitz.open(sys.argv[1]); rx = re.compile(sys.argv[2], re.I)
print(doc.page_count, 'pages', doc.metadata.get('title'))
for i, p in enumerate(doc):
    t = p.get_text()
    hits = [l.strip() for l in t.splitlines() if rx.search(l)]
    if hits: print(f'p{i+1}:', ' | '.join(h[:110] for h in hits[:7]))
