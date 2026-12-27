import os,sys,json,hashlib,re
R="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/paquet/"
S=R+"PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/"; C=R+"Packages/rays-aircraft-tbm960-nez/SimObjects/Airplanes/Rays_TBM960_Nez/"
def liste(b):
    o={}
    for d,_,f in os.walk(b):
        for x in f:
            p=os.path.join(d,x).replace("\\","/"); o[p[len(b):]]=p
    return o
a,b=liste(S),liste(C)
print("source",len(a),"compile",len(b))
print("SEULEMENT SOURCE :",[x for x in sorted(a) if x not in b])
print("SEULEMENT COMPILE :",[(x,os.path.getsize(b[x])) for x in sorted(b) if x not in a])
dif=[x for x in sorted(a) if x in b and open(a[x],'rb').read()!=open(b[x],'rb').read()]
print("DIFFERENTS :",[(x,os.path.getsize(a[x]),os.path.getsize(b[x])) for x in dif])
P=R+"Packages/rays-aircraft-tbm960-nez/"
L=json.load(open(P+"layout.json",encoding='utf-8-sig'))['content']; reel=liste(P)
lay={x['path']:x['size'] for x in L}
print("layout",len(lay),"reel",len(reel))
man=[x for x in sorted(lay) if x not in reel]; print("DANS LAYOUT, PAS DANS LA COPIE:",len(man),man[:80])
print("PAS DANS LAYOUT:",[x for x in sorted(reel) if x not in lay])
print("TAILLES DIFFERENTES:",[(x,lay[x],os.path.getsize(reel[x])) for x in lay if x in reel and lay[x]!=os.path.getsize(reel[x])])
print(open(P+"manifest.json",encoding='utf-8-sig').read())
