# -*- coding: utf-8 -*-
"""lire_forum.py : lit le texte public de fils du forum des developpeurs (Discourse, format JSON) dans mesure_sol/doc."""
import sys,re,json,html,urllib.request,time
D='mesure_sol/doc/'
def lire(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0","Accept":"application/json"}),timeout=60).read().decode("utf-8","replace")
def net(h): h=re.sub(r"<img[^>]*alt=\"([^\"]*)\"[^>]*>",r"[image \1]",h); h=re.sub(r"<(br|/p|/li|/div|/blockquote|/h\d|/pre)[^>]*>","\n",h); h=re.sub(r"<[^>]+>","",h); return re.sub(r"\n\s*\n+","\n",html.unescape(h)).strip()
for a in sys.argv[1:]:
    site,i=a.split(':'); B={'dev':'https://devsupport.flightsimulator.com','jeu':'https://forums.flightsimulator.com'}[site]
    try:
        o=[]; n=1; tit=''; tot=1; vus=set()
        while n<=12:
            d=json.loads(lire('%s/t/%s.json?page=%d'%(B,i,n))); tit=d['title']; tot=d['posts_count']; P=[p for p in d['post_stream']['posts'] if p['id'] not in vus]
            if not P: break
            for p in P: vus.add(p['id']); o.append('--- #%d %s%s %s\n%s'%(p['post_number'],p['username'],' [equipe]' if p.get('staff') or p.get('moderator') or (p.get('user_title') or '') or (p.get('primary_group_name') or '') else '',p['created_at'][:10],net(p['cooked'])))
            if len(vus)>=tot: break
            n+=1; time.sleep(.6)
        open(D+'fil_%s_%s.txt'%(site,i),'w',encoding='utf-8').write('SOURCE %s/t/%s\nTITRE %s\n'%(B,i,tit)+'\n'.join(o)); print(a,tit,len(vus),'/',tot)
    except Exception as e: print(a,repr(e)[:160])
