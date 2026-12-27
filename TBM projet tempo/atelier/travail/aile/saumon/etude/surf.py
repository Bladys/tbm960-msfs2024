# charge la surface corrigee de mon module et remplace S.PEAU par elle
_s=open(sys.argv[2]+"/partie1_surface.py",encoding="utf-8").read(); _ns={}; exec(_s[:_s.index("# ==== FIN DE LA SURFACE")],_ns); BOUT=_ns["BOUT"]; brut=_ns["brut"]; ba=_ns["ba"]; pt=_ns["pt"]; nm=_ns["nm"]; S.PEAU.point=BOUT.point; S.PEAU.normale=BOUT.normale
