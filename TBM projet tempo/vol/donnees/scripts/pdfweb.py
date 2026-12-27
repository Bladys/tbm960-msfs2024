# pdfweb.py fichier.pdf [a-b] [--mots] : texte d'un PDF lu sur le web, mis en lignes d'apres les coordonnees
import sys, warnings
warnings.filterwarnings('ignore')
import pymupdf
f=sys.argv[1]; doc=pymupdf.open(f)
def lignes(p,tol=2.2):
    ws=p.get_text('words')
    ws.sort(key=lambda w:((w[1]+w[3])/2,w[0]))
    out=[];cur=[];y=None
    for w in ws:
        yc=(w[1]+w[3])/2
        if y is None or abs(yc-y)<=tol: cur.append(w); y=yc if y is None else (y*.7+yc*.3)
        else: out.append(cur);cur=[w];y=yc
    if cur: out.append(cur)
    r=[]
    for l in out:
        l.sort(key=lambda w:w[0]); s='';x=None
        for w in l:
            if x is None: s+=' '*max(0,int((w[0]-30)/5))
            else:
                g=w[0]-x; s+=' ' if g<5 else ' '*max(2,int(g/5))
            s+=w[4]; x=w[2]
        r.append(s)
    return r
a,b=1,len(doc)
if len(sys.argv)>2 and '-' in sys.argv[2]: a,b=map(int,sys.argv[2].split('-'))
print('pages',len(doc),doc.metadata.get('title'))
for n in range(a,min(b,len(doc))+1):
    print(f'=== page {n} ===')
    for l in lignes(doc[n-1]): print(l)
