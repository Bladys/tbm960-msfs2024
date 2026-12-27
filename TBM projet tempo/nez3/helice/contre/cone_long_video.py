import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from vrillage_video_av import *
w=g0.x; print("L/Rb %.3f ; dv (vis) %.3f ; L = %.2f in pour Rb %.2f ; axe pale / bord arriere %.2f"%(L,dv,L*w[7],w[7],w[8]))
J=np.linalg.pinv(g0.jac.T@g0.jac)*2*g0.cost/(len(g0.fun)-len(w)); print("incertitudes Rb, a, calage",np.sqrt(np.diag(J))[7:10].round(2))
# Rb est retenu a 10,05 par un poids : le liberer
def r3(w): e=res(w,lambda r:0.); return e[:-1]
g=least_squares(r3,g0.x,loss='soft_l1',max_nfev=300); w=g.x; J=np.linalg.pinv(g.jac.T@g.jac)*2*g.cost/(len(g.fun)-len(w))
print("Rb libre : Rb %.2f +- %.2f  L %.2f  axe pale / bord arriere %.2f +- %.2f calage %.1f cout %.2f"%(w[7],np.sqrt(J[7,7]),L*w[7],w[8],np.sqrt(J[8,8]),w[9],g.cost))
