import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
def ecrit(n,t): open(S+n+".neuf","w",encoding="utf-8").write(t); os.replace(S+n+".neuf",S+n)
f=open(S+"familles.py",encoding="utf-8").read()
f=une(f,"boitier carre de 23,8 mm a coins coupes, pastille ronde de 19 mm (verrou) au ras de la face, tige, et patte fixe qui descend de la tole derriere lui.","boitier carre de 23,6 mm a coins coupes, 15 mm devant la tole, pastille ronde de 19 mm (verrou) au ras de la face, tige, et patte fixe qui descend de la tole derriere lui.")
f=une(f,"l, h, e = 23.8, 11.5, 10.0","l, h, e = 23.6, 16.5, 9.5"); ecrit("familles.py",f)
p=open(S+"places.py",encoding="utf-8").read(); p=une(p,'"fond", 324.0, -282.3,','"fond", 322.5, -280.4,'); ecrit("places.py",p)
t=open(S+"structure.py",encoding="utf-8").read()
t=une(t,"g = [v < -267.15 and abs(u) < 400 for u, v in c]","g = [(v < -267.15 or (abs(abs(u) - CONSOLE) < .3 and v < vc(3.9) + .1)) and abs(u) < 400 for u, v in c]"); ecrit("structure.py",t)
a=open(S+"apercu.py",encoding="utf-8").read(); a=une(a,"ph_5d=dict(oeil=(-8.5, 14.6, -135.5), vise=(-13.2, 3.6, -114.6), champ=14)","ph_5d=dict(oeil=(-7.8, 16.5, -138.6), vise=(-13.2, 3.6, -114.6), champ=12)"); ecrit("apercu.py",a); print("ok")
