import fitz,json,collections,re
doc=fitz.open('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf')
idx=json.load(open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/avionique/index_pages.json'))
cols=collections.Counter()
msgs=collections.defaultdict(lambda: collections.defaultdict(list))
for p in range(1,doc.page_count+1):
    pg=doc[p-1]
    for b in pg.get_text('dict')['blocks']:
        if b['type']!=0: continue
        for l in b['lines']:
            # merge adjacent spans with same colour
            cur=None
            for s in l['spans']:
                t=s['text']
                if not t.strip(): continue
                if 'DO NOT USE FOR FLIGHT' in t: continue
                c=s['color']
                cols[c]+=1
                if c in (0,): 
                    continue
                msgs[c][t.strip()].append(p)
json.dump({hex(c):{t:sorted(set(v)) for t,v in m.items()} for c,m in msgs.items()},open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/avionique/couleurs_brut.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
print({hex(c):n for c,n in cols.most_common()})
for c in msgs:
    print('#####',hex(c),len(msgs[c]))
