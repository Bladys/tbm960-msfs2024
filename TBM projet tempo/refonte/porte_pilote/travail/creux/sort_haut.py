import sys,os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"atelier_c.py"),encoding="utf8").read().split("def mat(nom)")[0])
o=next(d for d in D if (d.get("nom") if isinstance(d,dict) else "")=="PP_GARNITURE_HAUT") if isinstance(D[0],dict) else D[0]
p=o["p"]; M=np.array(p.matrix_world); V=np.array([v.co for v in p.data.vertices])@M[:3,:3].T+M[:3,3]; V=np.stack([V[:,0],V[:,2],-V[:,1]],1); V=V/IN if abs(V).max()<10 else V; p.data.calc_loop_triangles(); T=np.array([tuple(t.vertices) for t in p.data.loop_triangles]); np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)),"haut_m.npz"),V=V,T=T); print("OK",V.shape,T.shape,V.min(0),V.max(0))
