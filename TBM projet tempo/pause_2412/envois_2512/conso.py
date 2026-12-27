"""conso.py : consommation ponderee par heure et par agent depuis le debut de la fenetre hebdomadaire (24/12 17 h UTC)"""
import os,re,sys,json,time,collections
from concurrent.futures import ProcessPoolExecutor
S=r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960"; T0="2026-12-24T17:00"
rt=re.compile(rb'"timestamp":"(2026-12-2\d)T(\d\d):(\d\d)'); ri=re.compile(rb'"id":"(msg_[^"]+)"')
def un(p):
    out={}; n=os.path.getsize(p); lim=time.time()+45; fini=True
    with open(p,'rb') as f:
        if n>600e6: f.seek(n-600_000_000); f.readline()
        for l in f:
            if time.time()>lim: fini=False; break
            if b'"usage":{' not in l or b'"type":"assistant"' not in l: continue
            t=rt.search(l); i=ri.search(l)
            if not t or not i: continue
            h=(t[1]+b'T'+t[2]+b':'+t[3]).decode()
            if h<T0: continue
            k=l.rfind(b'"usage":{'); u=l[k:k+900]
            g=lambda c:(lambda m:int(m[1]) if m else 0)(re.search(b'"'+c+b'":(\\d+)',u))
            m=re.search(rb'"model":"([^"]+)"',l); mo=m[1].decode() if m else ''
            out[i[1]]=(h,g(b'input_tokens'),g(b'cache_creation_input_tokens'),g(b'cache_read_input_tokens'),g(b'output_tokens'),mo)
    return p,out,fini
if __name__=='__main__':
    L=[]; t0=time.mktime((2026,12,24,18,0,0,0,0,0))
    for d,_,fs in os.walk(S):
        for f in fs:
            p=os.path.join(d,f)
            if f.endswith('.jsonl') and 'journal' not in f and os.path.getmtime(p)>t0: L.append(p)
    L.sort(key=os.path.getsize,reverse=True); H=collections.Counter(); A={}; vus=set(); inc=[]
    with ProcessPoolExecutor(8) as ex:
        for p,o,ok in ex.map(un,L):
            if not ok: inc.append(p[-50:])
            a=collections.Counter(); n=os.path.basename(p)[:-6]
            for i,(h,x,cc,cr,ou,mo) in o.items():
                if i in vus: continue
                vus.add(i); w=(x+2*cc+.1*cr+5*ou)*(.6 if 'sonnet' in mo else 1); H[h[:13]]+=w; a[h[:13]]+=w; a['n']+=1; a['lu']=max(a['lu'],cr)
            A[n]=a
    tot=sum(H.values()); print(len(L),'fichiers ; incomplets',inc,'; total %.0f M'%(tot/1e6))
    for h in sorted(H): print(h,'%.1f M  %.1f %%'%(H[h]/1e6,72*H[h]/tot))
    R=sorted(H)[-3:]; print('--- 3 dernieres heures, par agent')
    for n,a in sorted(A.items(),key=lambda z:-sum(z[1][h] for h in R))[:32]: print('%-26s %5.2f %%  dernier %5.2f  appels %d contexte max %dk'%(n[:26],72*sum(a[h] for h in R)/tot,72*a[R[-1]]/tot,a['n'],a['lu']/1000))
