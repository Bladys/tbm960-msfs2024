R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
r('''def forge(fonction, lo, hi, nom, triangles,''','''def _normales(ob, f, M):
    """normales des coins prolongees depuis l'interieur de chaque triangle : une grande face plane reste plane jusqu'a son arete, seuls les petits triangles des conges tournent"""
    me = ob.data; V = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", V); W = np.diag([IN, IN, IN, 1.0]) @ fd.VERS_BLENDER @ M; V = (V.reshape(-1, 3) - W[:3, 3]) @ np.linalg.inv(W[:3, :3]).T
    F = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 3); C = V[F].mean(1); lit = lambda Q: fd.gradient(f, fd._projette(f, Q.reshape(-1, 3), 1, .03))
    Nc = np.repeat(lit(C), 3, 0); N = 2 * lit((V[F] + C[:, None]) / 2) - Nc; G_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); G_ = np.repeat(G_ / np.maximum(np.linalg.norm(G_, axis=1, keepdims=True), 1e-12), 3, 0)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); k = (N * G_).sum(1) < .5; N[k] = G_[k]; me.normals_split_custom_set((N @ (W[:3, :3] / IN).T).tolist()); me.update(); return ob


def forge(fonction, lo, hi, nom, triangles,''')
r('''    try: return coule(f, lo, hi, nom, None, fin, MJ if M is None else M, pas, zones=zones, vif=vif)
''','''    try: return _normales(coule(f, lo, hi, nom, None, fin, MJ if M is None else M, pas, zones=zones, vif=vif), f, MJ if M is None else M)
''')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
