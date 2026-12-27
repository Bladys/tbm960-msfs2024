import livree as V, marges
if __import__("sys").argv[1:] != ["marges"]: V.aile(("TBM960_VOILURE_ALBD.png",))
for so in ("ALBD", "COMP"): marges.passe("VOILURE", so, True)
print("VOILURE FINIE")
