import os, sys, math, numpy as np
Z="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/"
def ch(n,L):
    f=Z+"src/"+n; t=open(f,encoding="utf-8").read()
    for a,b in L: assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
    compile(t,n,"exec"); open(f+".neuf","w",encoding="utf-8",newline="\n").write(t); os.replace(f+".neuf",f)
ch("familles.py",[("pied = .2; sol = lambda y: -tg * y; H = lambda y: max(.12, zf - sol(y))","pied = lambda h: min(.2, .3 * h); sol = lambda y: -tg * y; H = lambda y: max(.06, zf - sol(y))"),
("max(.02, h - pied - ec(h))","max(.02, h - pied(h) - ec(h))"),("lambda h: pied + pt(h)[1]","lambda h: pied(h) + pt(h)[1]"),
("stele(14.6, -20.1, 2.5, 7.1,","stele(14.6, -20.1, 2.5, 7.15,"),("stele(21.2, -20.16, 3.0, 7.1,","stele(21.2, -20.16, 3.0, 7.15,")])
ch("structure.py",[("cercle(*T[\"D\"], 36.0, 24), f, l, h]","cercle(*T[\"D\"], 36.0, 24), f, l, h, cercle(316.6, -41.97, 6.6, 16)]      # le dernier : passage de la tige de la prise statique")])
