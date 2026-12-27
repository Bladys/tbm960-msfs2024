W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/"
f=W+"src/pieces_fus_porte_pilote.py"; s=open(f,encoding="utf8",newline="").read()
a=s.index('    p = coque(c, "phare_optique"); z = np.array('); z=s.index('\n',a)
s=s[:a]+'''    p = coque(c, "phare_optique"); q = np.array([np.mean([p.v[i] for i in t], 0) for t in p.f]); d = np.hypot(q[:, 0], q[:, 1]); k = np.floor(np.arctan2(q[:, 1], q[:, 0]) / (2 * PI_ / n)).astype(int) % 2 == 0
    p.m = ["plastique_blanc" if b else m for b, m in zip(k & (d > .47 * r) & (d < .94 * r) & (q[:, 2] > -.33), p.m)]; return p          # facettes claires et brillantes en alternance'''+s[z:]
open(f,"w",encoding="utf8",newline="").write(s); compile(s,f,"exec"); print("ok")
