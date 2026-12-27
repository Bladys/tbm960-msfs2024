import os,sys,math
os.environ["FAMILLE"]="aile"; sys.path.insert(0,"../../atelier/commun"); import chemin
import numpy as np, cotes_aile as G, surface_aile as S
np.set_printoptions(precision=3,suppress=True,linewidth=180)
src=open("../../atelier/aile/pieces_aile_saumon.py",encoding="utf-8").read()
a=src.index("def _av(q): q = np.asarray(q, float); return _AV(q)"); b=src.index("def ba(q)")
neuf='''# Bord d'attaque total : la somme de deux tables mesurees ondulait de 1,4 mm entre q 233 et 239, assez pour briser les rayures de reflet au-dessus de la baie des feux. Il suit maintenant la droite de l'aile jusqu'a 237 puis la quitte en cube
# (q - 237)^3, a 1,6 mm au plus des memes mesures, et rejoint la table a partir de 242.
def _quitte(q): q = np.asarray(q, float); return S.a_ba(q) + float(_BA0(231.0) - S.a_ba(231.0)) - .0172 * np.maximum(q - 237.0, 0) ** 3
_gq = np.arange(229.0, 270.0, .25); _w = _doux(_gq, 240.2, 243.2); _BC = _souple(_gq, (1 - _w) * (_quitte(_gq) - _BA0(_gq)) + _w * _AV(_gq), .9)
def _av(q): q = np.asarray(q, float); return _BC(q) * _doux(q, 231.0, 233.0)
'''
open("t5_saumon.py","w",encoding="utf-8").write(src[:a]+neuf+src[b:])
for f in ("../../atelier/aile/pieces_aile_saumon.py","t5_saumon.py"):
    t=open(f,encoding="utf-8").read(); t=t[t.index("# ================================================================== 1. SURFACE"):t.index("# ==== FIN DE LA SURFACE")]
    M=dict(np=np,G=G,S=S,math=math); exec(compile(t,"s","exec"),M)
    q=np.arange(230,256,.5); print(f); B=M["ba"](q); L=S.a_ba(q)-B; print(np.c_[q,B,L,np.gradient(np.gradient(L,.5),.5)][::1].T)
