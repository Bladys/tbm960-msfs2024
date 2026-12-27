D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/portes/src/fuselage/"
f = D + "pieces_fus_coffre.py"; s = open(f, "rb").read().decode("utf-8")
a = "[tuple(t[::-1]) for t in tr], [[tuple(P[i]) for i in t[::-1]] for t in tr], \"plenum_beige\"); L.append(d_(garde_sens(p.T(INCL)), \"SOUTE_TABLETTE\","; b = "[tuple(t) for t in tr], [[tuple(P[i]) for i in t] for t in tr], \"plenum_beige\"); L.append(d_(garde_sens(p.T(INCL)), \"SOUTE_TABLETTE\","
assert s.count(a) == 1; s = s.replace(a, b); open(f, "wb").write(s.encode("utf-8")); print("ok")
