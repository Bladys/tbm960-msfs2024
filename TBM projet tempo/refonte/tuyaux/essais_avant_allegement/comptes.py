# triangles construits de mes fonctions, sans Blender : banc (defaut), "commun" ou "avant"
import sys; sys.dont_write_bytecode = True
B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"
sys.path[:0] = [B + "tuyaux/avant"] if "avant" in sys.argv else []
sys.path.insert(1 if "avant" in sys.argv else 0, B + ("avion/src" if {"commun", "avant"} & set(sys.argv) else "tuyaux/banc/avion/src"))
sys.path.append(B + "tuyaux/essais")
c0 = list(sys.path); import atelier; sys.path[:] = c0
for m in [k for k in sys.modules if k in ("pieces_alentour",)]: del sys.modules[m]
import pieces_alentour as P; print(P.__file__)
def tri(q): return sum(len(f) - 2 for f in q.f)
N = {"tubes_prelevement": ["TUBES"], "colliers_prelevement": ["COLLIERS_PREL"], "vannes_prelevement": ["VANNES"], "ferrures_vertes": ["FERRURES_VERTES"], "caisson": ["CAISSON_ISOLE", "CAISSON_FERRURES"], "durites": ["GAINES_ANTIFEU", "GAINES_ANNELEES", "TRESSES", "COLLIERS_DURITES"], "plenum": ["PLENUM", "PLENUM_RACCORD"], "radiateur_huile": ["RADIATEUR"], "climatisation_droite": ["CONDENSEUR"], "degivrage_levre": ["DEGIVRAGE"], "conduit_admission": ["CONDUIT", "BRIDES"], "sorties_separateur": ["SORTIES_SEP"], "equipements_prise": ["EQUIP"], "tuyere": ["TUYERE"]}
for f, n in N.items():
    q = getattr(P, f)(); q = q if isinstance(q, (tuple, list)) else (q,)
    print(f, {a: tri(b) for a, b in zip(n, q)})
