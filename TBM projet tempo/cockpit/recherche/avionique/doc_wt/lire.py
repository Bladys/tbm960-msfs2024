# Lit une page publique de la documentation du cadre avionique et la garde en texte.
import sys,re,html,urllib.request
from html.parser import HTMLParser
class T(HTMLParser):
    def __init__(s):
        super().__init__(); s.o=[]; s.on=0; s.skip=0; s.pre=0
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='article' : s.on+=1
        if not s.on: return
        if t in('script','style','svg','button','nav'): s.skip+=1
        if t in('p','div','section','ul','ol','table','tr','pre','blockquote'): s.o.append('\n')
        if t in('h1','h2','h3','h4','h5'): s.o.append('\n'+'#'*int(t[1])+' ')
        if t=='li': s.o.append('\n- ')
        if t in('td','th'): s.o.append(' | ')
        if t=='br': s.o.append('\n')
        if t=='pre': s.pre+=1
    def handle_endtag(s,t):
        if t=='article': s.on-=1
        if not s.on: return
        if t in('script','style','svg','button','nav') and s.skip: s.skip-=1
        if t=='pre': s.pre-=1
        if t in('p','h1','h2','h3','h4','tr','pre'): s.o.append('\n')
    def handle_data(s,d):
        if s.on and not s.skip: s.o.append(d)
def page(u):
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
    b=urllib.request.urlopen(r,timeout=40).read().decode('utf8','replace')
    p=T(); p.feed(b); x=''.join(p.o)
    x=x.replace('\u200b',''); x=re.sub(r'[ \t]+\n','\n',x); x=re.sub(r'\n{3,}','\n\n',x)
    return x
if __name__=='__main__':
    base='https://microsoft.github.io/msfs-avionics-mirror/2024/docs/'
    out=sys.argv[1]
    for c in sys.argv[2:]:
        x=page(base+c); n=c.strip('/').replace('/','__')+'.txt'
        open(out+'/'+n,'w',encoding='utf8').write('SOURCE '+base+c+'\n'+x); print(len(x),n)
