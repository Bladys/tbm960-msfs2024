from pbr import *
S = charge_pbr(["HELICE"], {"HELICE": {"PROPELLER_PITCH": .13}}, tour=-36. if False else 0.)
v = np.concatenate([s["V"].reshape(-1, 3) for s in S]); print(v.min(0).round(3), v.max(0).round(3)); o = np.array([v[np.abs(v[:, 0]) < .4][:, i].mean() for i in range(3)])
ax = np.array((0., 0., 0.)); 
# pale la plus haute : sommet
p = np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"] == "PROP_DETAIL_MESH"]); t = p[np.argmax(p[:, 1])]; print("bout de pale haute", t.round(3)); c = v[np.argmax(v[:, 2])]; print("pointe du cone", c.round(3))
m = t * .55 + np.array((c[0], c[1], t[2])) * .45
im, Q, mc, ma, F = rp(S, regarde(m + np.array((2.3, .0, .9)), m, .27), 950, 1180, MOI + "p19_pale.png", soleil=(.7, .6, .5)); moyennes(Q, mc, ma, F, .004)
cote(MOI + "p19_pale.png", "H:/TBM 980/TBM 960/TBM projet tempo/cone/c_pale.png", MOI + "cmp_pale.jpg", 1100, ("NOUS, en drapeau (livree Raystudio)", "Vrai TBM 960 (video, moteur arrete)"))
im, Q, mc, ma, F = rp(S, regarde(m + np.array((.55, .30, .45)), m + np.array((0, .12, .02)), .26), 1200, 950, MOI + "p19_pale_pres.png", soleil=(.7, .6, .5)); moyennes(Q, mc, ma, F, .004)
