# page du PDF -> numéro de page du manuel et titre du paragraphe courant
import pymupdf,re,json,sys
d=pymupdf.open('H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf')
out={};tit=''
for i,p in enumerate(d,1):
    t=p.get_text('text'); m=re.search(r'Page\s+([0-9A-Z]+\.[0-9A-Z]+\.?[0-9A-Z]*)',t)
    # titres "5.11 - Cruise Performance" : police la plus grande
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            s=' '.join(x['text'] for x in l['spans']).strip()
            if re.match(r'^\d+[A-Z]?\.\d+\s*-',s) and max(x['size'] for x in l['spans'])>=10: tit=re.sub(r'\s+',' ',s)
            elif re.match(r'^\d+[A-Z]?\.\d+$',s) and max(x['size'] for x in l['spans'])>=10:
                suite=[ ' '.join(x['text'] for x in l2['spans']).strip() for b2 in p.get_text('dict')['blocks'] for l2 in b2.get('lines',[]) if abs(l2['bbox'][1]-l['bbox'][1])<3 and l2 is not l]
                tit=s+' - '+re.sub(r'\s+',' ',' '.join(x.strip(' -') for x in suite if x.strip(' -') and x!=s))
    out[i]={'manuel':m.group(1) if m else None,'section':tit}
json.dump(out,open('H:/TBM 980/TBM 960/TBM projet tempo/vol/donnees/scripts/pages_manuel.json','w',encoding='utf8'),ensure_ascii=False)
for a in sys.argv[1:]: print(a,out[int(a)])
