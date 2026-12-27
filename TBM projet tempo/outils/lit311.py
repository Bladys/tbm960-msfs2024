import json,sys
G={g['k']:g for g in json.load(open(sys.argv[1]))}
E=505.24/297.34   # pouces par point (envergure 12,833 m)
print('echelle',E,'in/pt')
y0=205.65
def pr(k,cx):
    vus=[]
    for x,y in G[k]['pts']:
        q=(round((y-y0)*E,1),round((x-cx)*E,1))
        if not vus or q!=vus[-1]: vus.append(q)
    print('trace',k,'rect',G[k]['r']); print('   ',vus)
cx=197.84
for k in (30,29,18,28,8): pr(k,cx)
print('--- joints'); pr(19,cx)
pr(33,cx)
print('--- 32'); pr(32,cx)
