import fitz,sys,warnings
warnings.filterwarnings('ignore')
d=fitz.open(r'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf')
out=r'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/manuel/'
# usage: rendu.py zoom page [page ...]   or rendu.py zoom page:x0,y0,x1,y1:name
z=float(sys.argv[1])
for a in sys.argv[2:]:
    q=a.split(':')
    n=int(q[0]); clip=None; nm=f'r{n:03d}'
    if len(q)>1 and q[1]:
        clip=fitz.Rect(*[float(v) for v in q[1].split(',')])
    if len(q)>2: nm=q[2]
    pm=d[n-1].get_pixmap(matrix=fitz.Matrix(z,z),clip=clip)
    pm.save(out+nm+'.png'); print(nm,pm.width,pm.height)
