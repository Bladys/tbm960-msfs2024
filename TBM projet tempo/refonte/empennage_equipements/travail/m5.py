import sys; F = sys.argv[1]; s = open(F, "rb").read().decode()
for a, b in [("(y entre 19,76 et 20,24 : l'export les reconnaît ainsi)", "(abaissé de .045 : y moyen à moins de .24 de 19,999, l'export les reconnaît ainsi)"),
             ("q = q + cuve(i * .070, j * .070, .036, .10); e = e + puce(i * .070, j * .070, .046, .108)", "q = q + cuve(i * .070 - .045, j * .070, .036, .10); e = e + puce(i * .070 - .045, j * .070, .046, .108)")]:
    assert s.count(a) == 1, a; s = s.replace(a, b)
compile(s, F, "exec"); open(F, "wb").write(s.encode()); print("ok")
