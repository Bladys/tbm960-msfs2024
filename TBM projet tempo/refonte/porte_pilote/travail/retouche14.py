S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r("V[k] = V2[k]; m |= k; me = bpy.data.meshes.new(nom)","V[k] = V2[k]; m |= k; hors = m & (np.abs(C._par_paquets(f, V)) > .025); V[hors] = V0[hors]; m &= ~hors; print('      %d sommets cales hors de la surface, rendus a leur place' % hors.sum()); me = bpy.data.meshes.new(nom)")
r("n0 = len(F_); V, m = accroche(V, L, .9 * pas)","n0 = len(F_); V0 = V.copy(); V, m = accroche(V, L, .9 * pas)")
r("    if f is f_haut: L += [(lambda P: levre_(REL(P))[0], lambda P: levre_(REL(P))[1], 0), (lambda P: levre_(REL(P))[2], lambda P: levre_(REL(P))[1], 0),","    if f is f_haut: bout = lambda P: (lambda r: np.where((r[14] > -1.2) & (r[3] > -1.6), levre_(r)[1], 9.0))(REL(P)); L += [(lambda P: levre_(REL(P))[0], bout, 0), (lambda P: levre_(REL(P))[2], bout, 0),")
open(f,"w",encoding="utf-8",newline="\n").write(t)
