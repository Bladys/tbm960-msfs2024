S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r('RB.ruban(P, N, "couture_claire", leve=.006), "couture_claire", "Surpiqûre claire de l\'accoudoir"','RB.ruban(P, N, "couture_claire_double", leve=.006), "couture_claire_double", "Double surpiqûre claire du coussin de l\'accoudoir"')
r("def coutures():\n","def rainure_acc():\n    \"\"\"rainure d'ombre entre le coussin de l'accoudoir et sa joue, .62 in sous la surpiqure : sillon noir a fleur du cuir\"\"\"\n    P, N = np.array([pose_sur(f_acc, (17.5, float(pch(a, COUTURE)) - .62, a), (1.0, 0, 0)) for a in np.arange(-139.4, -119.6, .75)]).transpose(1, 0, 2); P, N = suit_(\"PP_ACCOUDOIR\", P, N); return RB.ruban(P, N, \"passepoil_sombre\", section=RB.plat(.070), leve=.006)\n\n\ndef coutures():\n")
r("leve=-.012) + rainure_av()","leve=-.012) + rainure_av() + rainure_acc()")
open(f,"w",encoding="utf-8",newline="\n").write(t)
