import fitz,sys,warnings
warnings.filterwarnings('ignore')
d=fitz.open(r'C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/webfetch-1797937428221-go7cm9.pdf')
out=r'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/manuel/'
z=float(sys.argv[1])
for a in sys.argv[2:]:
    q=a.split(':'); n=int(q[0]); clip=None; nm=f'n{n:03d}'
    if len(q)>1 and q[1]: clip=fitz.Rect(*[float(v) for v in q[1].split(',')])
    if len(q)>2: nm=q[2]
    pg=d[n-1]; pm=pg.get_pixmap(matrix=fitz.Matrix(z,z),clip=clip); pm.save(out+nm+'.png'); print(nm,pm.width,pm.height,pg.rect,[ (i[2],i[3]) for i in pg.get_images()][:4])
