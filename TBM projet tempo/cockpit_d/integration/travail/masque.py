import sys,re; sys.path.insert(0,'../../poste/outils'); import developpe, difflib
src=open('projet/model/TBM960_COCKPIT.xml',encoding='utf-8').read()
C=re.search(r'<Component ID="MASQUE_01">.*?\n\t\t</Component>',src,re.S).group(0)
tete=src[:src.index('<Component ')]; queue=src[src.rindex('</Component>')+12:]
i=src.index('<Component '); inc=src[:src.rindex('\n',0,i)].rstrip(); inc=inc[:inc.rindex('\n\t\t<!--')] if inc.rstrip().endswith('-->') and '\n\t\t<!--' in inc[-900:] else inc
V={'avec':C,'sans':C.replace('\t\t\t\t<ANIM_NAME>SIE_023_01_MASQUE</ANIM_NAME>\n',''),'ancienne':re.sub(r'\t\t\t\t<(NODE_ID|MOUSERECT_HIGHLIGHT_NODE_ID|PART_ID|ANIM_NAME)>.*\n','',C)}
def texte(e,p=0): 
    r='  '*p+e.nom+' '+' '.join('%s=%s'%x for x in e.att.items())+' '+(e.txt or '').strip()[:160]+'\n'; return r+''.join(texte(y,p+1) for y in e.enf)
R={}
for k,c in V.items():
    f='travail/masque_%s.xml'%k; open(f,'w',encoding='utf-8').write(inc+'\n\t\t'+c+queue); _,_,o=developpe.charge(f); R[k]=texte(o)
    print(k,len(R[k]),[l.strip()[:150] for l in R[k].splitlines() if 'nim' in l][:14])
print('\n'.join(list(difflib.unified_diff(R['ancienne'].splitlines(),R['avec'].splitlines(),lineterm='',n=0))[:40])[:2500])
