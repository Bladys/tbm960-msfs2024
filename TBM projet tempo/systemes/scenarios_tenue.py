# -*- coding: utf-8 -*-
"""SYS_TENUE : quand l'aide agit-elle ? Chaque ligne : ce qui change par rapport a l'avion arrete, freins a fond, pleine puissance, piste seche"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/systemes"); sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils")
import rpnc, source
code = compile(source.TENUE, "TENUE", "exec"); base = dict(A_A_MOI=1, A_SOL=1, A_SURFACE=4, A_ETAT_SOL=0, A_FREIN_PARC=0, A_FREIN_G=100, A_FREIN_D=100, A_VSOL=0.1, A_TRACTION=2700)
CAS = [("arret, deux pedales a fond", {}, 1), ("frein de parc seul", dict(A_FREIN_PARC=1, A_FREIN_G=0, A_FREIN_D=0), 1), ("une seule pedale", dict(A_FREIN_D=0), 0), ("pedales a moitie", dict(A_FREIN_G=50, A_FREIN_D=50), 0), ("pedales lachees", dict(A_FREIN_G=0, A_FREIN_D=0), 0),
       ("avion qui roule", dict(A_VSOL=3), 0), ("en vol", dict(A_SOL=0), 0), ("herbe", dict(A_SURFACE=1), 0), ("piste mouillee", dict(A_ETAT_SOL=1), 0), ("neige", dict(A_ETAT_SOL=3), 0), ("ralenti", dict(A_TRACTION=125), 0), ("inversion", dict(A_TRACTION=-800), 0), ("avion d'un autre joueur", dict(A_A_MOI=0), 0)]
n = 0
for nom, d, attendu in CAS:
    m = rpnc.Monde(source.SIM, **{**{"A_" + k: 0 for k in source.SIM}, **base, **d}); m.tourne(code); agit = int(m.get("A_VITESSE_Z", None) == 0 and "A_VITESSE_Z" in m); ok = agit == attendu and int(m["L_SYS_TENUE"]) == attendu; n += ok; print("%-28s aide %d  %s" % (nom, agit, "bon" if ok else "MAUVAIS"))
print("%d sur %d" % (n, len(CAS)))
