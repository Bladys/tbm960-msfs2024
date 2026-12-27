from atelier import *
s = lambda v: tuple(int(round(255 * (12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055))) for c in v[:3])
for n in sorted(FIN):
    v = FIN[n]
    try: c = v.get("c") or v.get("couleur") or v.get("base") if isinstance(v, dict) else v[0]
    except Exception: c = None
    print(n, s(c) if c is not None and hasattr(c, "__len__") else "", {k: q for k, q in v.items() if k not in ("c", "couleur", "base")} if isinstance(v, dict) else v[1:])
