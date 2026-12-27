S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"
def m(f,a,b):
    t=open(S+f,encoding="utf-8").read(); assert t.count(a)==1,(t.count(a),a[:80]); open(S+f,"w",encoding="utf-8",newline="\n").write(t.replace(a,b))
m("dessins_fus_porte_pilote.py","pt(r0 + .012, 97.5 - 23.6 * k / 30) for k in range(31)] + [pt(1.005, 85.7)]","pt(r0 + .012, 94.7 - 18.0 * k / 30) for k in range(31)] + [pt(.955, 85.7)]")
m("pieces_fus_porte_pilote.py","(zb - .10, .90), (zb + .012, .87), (zb + .055, .825), (zb + .085, .770), (zb + .092, .715), (zb + .078, .655)","(zb - .10, .82), (zb + .012, .795), (zb + .055, .765), (zb + .085, .730), (zb + .092, .695), (zb + .078, .650)")
