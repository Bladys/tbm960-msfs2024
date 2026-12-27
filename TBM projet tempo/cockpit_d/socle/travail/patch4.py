B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/"
def chg(f, paires):
    s = open(B + f, encoding="utf-8").read()
    for a, b in paires:
        assert s.count(a) == 1, (f, s.count(a), a[:80]); s = s.replace(a, b)
    open(B + f, "w", encoding="utf-8", newline="\n").write(s)
chg("cuire.py", [
    ("PASSES = dict(NUM=1, COULEUR=6, ORM=6, MASQUES=20, NORMALE=14, AO=28, ENSEMBLE=48)", "PASSES = dict(NUM=1, COULEUR=5, ORM=4, MASQUES=14, NORMALE=10, AO=28, ENSEMBLE=48)"),
    ('''        else: nt.links.new(N["PBR"].outputs[0], s)


def zone(''', '''        elif mode in ("AO", "ENSEMBLE"):                  # matiere nue : les grains ne sont pas recalcules a chaque rayon
            if "NU" not in N: N.new("ShaderNodeBsdfDiffuse").name = "NU"
            nt.links.new(N["NU"].outputs[0], s)
        else: nt.links.new(N["PBR"].outputs[0], s)


def zone('''),
])
print("ok")
