# prints the equipment-list pages of a PIM as compact rows
import sys,fitz,re
name,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
d=fitz.open('pdf/%s.pdf'%name)
for n in range(a,b+1):
    p=d[n-1]
    w=p.get_text('words')
    rows={}
    for x0,y0,x1,y1,t,*_ in w:
        k=round((y0+y1)/2/4)
        rows.setdefault(k,[]).append((x0,t))
    print('--- page',n)
    out=[]
    ks=sorted(rows)
    prev=None
    for k in ks:
        line=' '.join(t for x,t in sorted(rows[k]))
        print(line)
