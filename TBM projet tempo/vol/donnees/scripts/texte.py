# texte.py a-b c d ... : texte des pages du PDF, reconstruit ligne par ligne d'apres les coordonnees des mots
import sys, warnings
warnings.filterwarnings('ignore')
import pymupdf
doc=pymupdf.open(r'H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf')
def lignes(n,tol=2.2):
    ws=doc[n-1].get_text('words')
    ws=[w for w in ws if w[1]>52 and w[3]<560] if '--brut' not in sys.argv else ws
    ws.sort(key=lambda w:((w[1]+w[3])/2,w[0]))
    out=[];cur=[];y=None
    for w in ws:
        yc=(w[1]+w[3])/2
        if y is None or abs(yc-y)<=tol:
            cur.append(w); y=yc if y is None else (y*0.7+yc*0.3)
        else:
            out.append(cur);cur=[w];y=yc
    if cur: out.append(cur)
    res=[]
    for l in out:
        l.sort(key=lambda w:w[0])
        s='';x=None
        for w in l:
            if x is None: s+=' '*int((w[0]-20)/4.2)
            else:
                g=w[0]-x
                s+=' ' if g<4 else ' '*max(2,int(g/4.2))
            s+=w[4]; x=w[2]
        res.append(s)
    return res
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a.startswith('--'): continue
        if '-' in a: i,j=map(int,a.split('-'))
        else: i=j=int(a)
        for n in range(i,j+1):
            print(f'=== p{n} ===')
            for l in lignes(n): print(l)
