import os,json
R="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/paquet/"
P=R+"Packages/rays-aircraft-tbm960-nez/"
L=json.load(open(P+"layout.json",encoding='utf-8-sig'))['content']; lay={x['path'].lower():x['size'] for x in L}
reel={}
for d,_,f in os.walk(P):
    for x in f: q=os.path.join(d,x).replace("\\","/"); reel[q[len(P):].lower()]=os.path.getsize(q)
print(len(lay),len(reel))
abs_=[x for x in lay if x not in reel]; print("layout sans fichier dans la copie",len(abs_),"dont ktx2",sum(x.endswith('.ktx2') for x in abs_),[x for x in abs_ if not x.endswith('.ktx2')])
print("copie sans layout",[x for x in reel if x not in lay])
print("tailles",[(x,lay[x],reel[x]) for x in lay if x in reel and lay[x]!=reel[x]])
print("total",sum(lay.values()))
j={x[:-5] for x in lay if x.endswith('.ktx2.json')}; k={x for x in lay if x.endswith('.ktx2')}; print("json sans ktx2",j-k,"ktx2 sans json",k-j, len(k))
# projet reel compile : dates
O="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/projet/paquet_vieux_063623/Packages/rays-aircraft-tbm960-nez/"
n=0;m=[]
for x in L:
    q=O+x['path']
    if not os.path.exists(q): m.append(x['path'])
    elif os.path.getsize(q)!=x['size']: m.append((x['path'],x['size'],os.path.getsize(q)))
    else: n+=1
print("paquet compile complet du projet :",n,"conformes",m[:10])
