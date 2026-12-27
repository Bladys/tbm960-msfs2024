import sys,re,collections
t=open(sys.argv[1],encoding='utf-8').read()
for pat in (r'[a-z0-9\-]{10,150}cap-ring[a-z0-9\-]*',r'[a-z0-9\-]{5,150}engine-mount[a-z0-9\-]*',r'[a-z0-9\-]{5,100}nose-wheel[a-z0-9\-]*',r'commons\.wikimedia\.org/wiki/File:[^\s"\\\)]*(?:N850BN|F-RAXG|94_XG|146_XR|N755JG|PH-JRN|D-FELE|N835KM|7177613331|103|9003|VBY|Dsc_26|27881367003|0805|0807)[^\s"\\]*'):
    for k,n in sorted(collections.Counter(re.findall(pat,t)).items()): print(n,k[:230])
