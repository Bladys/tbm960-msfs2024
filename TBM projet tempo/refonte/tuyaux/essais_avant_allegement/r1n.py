from regle import *
P1 = np.array((15.667, 5.43, -3.85 - 35.324)); D1N = norme((.36, -.862, .356))
V_ = ("906", "874", "876", "873", "854")
ims = []
regle([("neuf", v, P1, D1N, -4.2, 5.2, 1.5) for v in V_], REF + "r1n.jpg", 95)
regle([("ancien", v, PA.C1, PA.D1, -4.2, 5.2, 1.5) for v in V_], REF + "r1a.jpg", 95)
a, b = Image.open(REF + "r1n.jpg"), Image.open(REF + "r1a.jpg"); o = Image.new("RGB", (a.width + b.width + 6, a.height)); o.paste(a, (0, 0)); o.paste(b, (a.width + 6, 0)); o.save(REF + "r1.jpg", quality=94); print(o.size)
