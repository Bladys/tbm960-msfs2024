from regle import *
from r1n import P1, D1N
regle([("haut", v, P1, D1N, -5.0, -1.9, 1.35) for v in ("906", "874", "876", "854")], REF + "r1h.jpg", 170)
regle([("bas", v, P1, D1N, .8, 5.3, 1.55) for v in ("906", "874", "876", "854")], REF + "r1b.jpg", 170)
a, b = Image.open(REF + "r1h.jpg"), Image.open(REF + "r1b.jpg"); o = Image.new("RGB", (a.width + b.width + 6, max(a.height, b.height)), "white"); o.paste(a, (0, 0)); o.paste(b, (a.width + 6, 0)); o.save(REF + "r1hb.jpg", quality=94); print(o.size)
