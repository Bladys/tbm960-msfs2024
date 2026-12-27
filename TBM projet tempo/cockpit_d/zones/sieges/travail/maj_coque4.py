S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/siege.py"
s=open(S,encoding="utf8").read()
a=s.index("    n = np.cross(V[f[:, 1]] - V[f[:, 0]]"); b=s.index("    uv0 = np.stack([s * X1, -w * lw], 1); uv, sv")
s=s[:a]+'''    f = np.where((np.cross(plan[f[:, 1]] - plan[f[:, 0]], plan[f[:, 2]] - plan[f[:, 0]]) > 0)[:, None], f, f[:, ::-1]); n = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]).sum(0); f = f if n[2] < 0 else f[:, ::-1]      # un seul sens pour toute la nappe, vers l'arriere
    h = 2e-3; sn = np.sign(s) * np.minimum(np.abs(s), 1 - .004); dw = F(np.minimum(w + h, 1), sn) - F(np.maximum(w - h, 0), sn); dq = F(w, sn + h) - F(w, sn - h); N = u(np.cross(dw, dq)); N = N if N[np.abs(s) < .5][:, 2].mean() < 0 else -N
'''+s[b:]
open(S,"w",encoding="utf8",newline="\n").write(s)
