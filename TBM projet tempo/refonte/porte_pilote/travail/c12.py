src=open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/c11.py").read().split("for c in (")[0].replace("photo=(12.76,21.94,-142.34),j1=(11.4,25.2,-135),","siege=(11.4,25.2,-135),").replace("< -.004","<SEU").replace("<-.004","<SEU")
exec(src)

for SEU in (.03,):
    for c in ((1.10,1.66,0,-7.5,162,.87,.092,.16),(1.06,1.57,-.13,-13,156.5,.87,.092,.16)): print(SEU,essai(*c),flush=True)
