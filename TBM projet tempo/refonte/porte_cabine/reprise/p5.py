F="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/pieces_fus_porte_cabine.py"
s=open(F,encoding="utf-8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("k = rampe(y, -14.35, -11.7); return","k = rampe(y, -14.4, -11.3); return")
r("(_bout_pan(y, u) - a) * .92, r=.12), a + 233.4)","(_bout_pan(y, u) - a) * .80, r=.20), a + 233.4)")
r("np.minimum(np.minimum(-.25 - w, 2.9 - u), a + 237.72))","np.minimum(np.minimum(-.25 - w, 2.9 - u), a - _bout_pan(y, u) - .37))")
r("np.minimum(-.16 - w, -237.66 - a))","np.minimum(-.16 - w, _bout_pan(y, u) + .43 - a))")
r("R.append((a0, ak,","R.append((a0 - .14, ak,")
r("k = VI.leger(K, T","k = VI.leger(K, T",0) if False else None
s=s.replace("R_[:, 1]], 1)))), .012, 6.0)","R_[:, 1]], 1)))), .035, 6.0)").replace("C_ = VI.leger(k, C_, .012, 6.0)","C_ = VI.leger(k, C_, .035, 6.0)")
r("(.25, -.065, 0), (.30, -.085, .45), (.34, -.10, .45), (.53, -.10, .45), (.58, -.07, 1), (.62, -.10, 1), (.74, -.10, 1), (.79, -.06, 1), (.79, .06, 0)]","(.25, -.065, 0), (.31, -.10, .45), (.53, -.10, .45), (.60, -.10, 1), (.74, -.10, 1), (.79, -.06, 1), (.79, .06, 0)]")
r('["garniture_grise"] * 3 + ["garniture_claire"] * 8 + ["garniture_grise"]','["garniture_grise"] * 3 + ["garniture_claire"] * 6 + ["garniture_grise"]')
# crochets : pied raccourci, hors de l'embase ; encoche un peu plus profonde
r("np.linspace(292, 362, 7)] + [an(368, re - .05), an(370, (ri + re) / 2), an(368, ri + .05)] + [an(t, ri) for t in np.linspace(362, 292, 7)]","np.linspace(292, 345, 6)] + [an(351, re - .05), an(353, (ri + re) / 2), an(351, ri + .05)] + [an(t, ri) for t in np.linspace(345, 292, 6)]")
r("r=.16), -w - .17)","r=.16), -w - .21)")
# triangles caches
r("(0, -.022), (-.15, -.022), (-.165, -.12), (-.225, -.54), (-.31, -.66), (-.42, -.72)]","(0, -.05), (-.21, -.62), (-.42, -.72)]")
r('"PC_GARNI_BAS", 4900','"PC_GARNI_BAS", 4500'); r('"PC_GARNI_BOSSE", 5150','"PC_GARNI_BOSSE", 4900'); r('"PC_POUTRE", 2900','"PC_POUTRE", 2650')
r('loft(S_, "cuir_clair")','loft(S_, "garniture_claire")')
open(F,"w",encoding="utf-8",newline="").write(s); print("ok")
