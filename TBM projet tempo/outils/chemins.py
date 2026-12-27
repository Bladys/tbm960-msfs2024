import sys, pymupdf
doc = pymupdf.open(sys.argv[1]); p = doc[int(sys.argv[2])-1]
print('page', p.rect, 'rotation', p.rotation)
d = p.get_drawings(); print('dessins vectoriels:', len(d), ' images:', len(p.get_images()))
for k, g in enumerate(d[:80]):
    it = g['items']; print(k, 'rect', [round(v,1) for v in g['rect']], 'n', len(it), 'types', ''.join(i[0][0] for i in it)[:60], 'w', g.get('width'))
print(p.get_text('words')[:60])
