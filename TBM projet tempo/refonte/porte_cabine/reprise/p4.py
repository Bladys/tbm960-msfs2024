F="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/pieces_fus_porte_cabine.py"
s=open(F,encoding="utf-8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("R_ = T.serre(T.propre(T.direct(K.de_theta(np.stack([T.tour(k.theta(R_[:, 0], R_[:, 1])), R_[:, 1]], 1)))), 4.0, 6.0)","R_ = VI.leger(K, T.propre(T.direct(K.de_theta(np.stack([T.tour(k.theta(R_[:, 0], R_[:, 1])), R_[:, 1]], 1)))), .012, 6.0)")
r('''k, C_ = __import__("pieces_fus_vitrage").bord_interieur("F3"); C_ = T.serre(C_, 4.0, 6.0); w''','''VI = __import__("pieces_fus_vitrage"); k, C_ = VI.bord_interieur("F3"); C_ = VI.leger(k, C_, .012, 6.0); w''')
open(F,"w",encoding="utf-8",newline="").write(s); print("ok")
