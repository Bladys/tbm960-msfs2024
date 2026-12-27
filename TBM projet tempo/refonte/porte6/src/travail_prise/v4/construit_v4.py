# bl construit_v4.py : construit.py tel quel (chemin ordinaire, AUCUN appel direct a decolle), sorties detournees vers v4/
T="H:/TBM 980/TBM 960/TBM projet tempo/"; _s=open(T+"refonte/porte6/src/travail_prise/construit.py",encoding="utf-8").read()
_o=open
class _L:          # porte_essai.py lu avec ses sorties detournees
    def __init__(self,p): self.p=p
    def read(self): return _o(self.p,encoding="utf-8").read().replace("refonte/porte6/src/travail_porte/blend.pkl","refonte/porte6/src/travail_prise/v4/blend.pkl").replace("refonte/porte6/sortie/pieces6_porte.blend","refonte/porte6/src/travail_prise/v4/ctl/gele_pieces6_porte.blend")
def open(p,*a,**k): return _L(p) if str(p).endswith("porte_essai.py") else _o(p,*a,**k)
exec(compile(_s,"construit.py","exec"))
