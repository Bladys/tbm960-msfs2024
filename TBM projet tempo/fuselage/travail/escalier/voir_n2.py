# -*- coding: utf-8 -*-
"""voir_fus.py avec mes cameras N2PD en plus (n2_vues.json) : memes options, photos=n2_bas,n2_mi,n2_tout"""
import sys, json, os
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/"; ICI_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,S); _l=json.load; X=_l(open(ICI_+"/n2_vues.json"))
def load(f,*a,**k):
    d=_l(f,*a,**k)
    if isinstance(d,dict) and "cameras" in d: d["cameras"].update(X["cameras"]); d["vues"].update(X["vues"])
    return d
json.load=load; exec(compile(open(S+"voir_fus.py",encoding="utf8").read(),S+"voir_fus.py","exec"),{"__file__":S+"voir_fus.py","__name__":"__main__"})
