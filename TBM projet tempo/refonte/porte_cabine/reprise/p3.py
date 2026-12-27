F="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/pieces_fus_porte_cabine.py"
s=open(F,encoding="utf-8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("k = rampe(y, -14.9, -12.1); return","k = rampe(y, -14.35, -11.7); return")
r('"""bord arriere du pan plat : droit contre le mur du chant, puis une courbe douce','"""bord arriere du pan plat : droit contre le mur du chant jusqu\'au pli, puis une courbe douce')
r("(.79, -.06, 1), (.79, .06, 1)]","(.79, -.06, 1), (.79, .06, 0)]")
r("np.minimum(r0 + .27 - x, 2.0 - y)","np.minimum(r0 + .27 + .45 * rampe(np.abs(a - C_POCHE[0]), 4.0, 5.3) - x, 2.0 - y)")
s=s.replace("return R_ + (e * f)[:, None] * w, w, f","return R_ + (e * f)[:, None] * w, w, f")
open(F,"w",encoding="utf-8",newline="").write(s); print("ok")
