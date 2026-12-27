# tube droit : coude abaisse et aminci au passage de la peau (N961PG : jour noir 0,8 devant, 1,3 dessus, 0,7 dessous)
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/capot_dehors/src/"
def lit(n): t=open(D+n,encoding="utf-8",newline="").read(); return t.replace("\r\n","\n"),("\r\n" if "\r\n" in t else "\n")
def ecrit(n,t,nl): open(D+n,"w",encoding="utf-8",newline="").write(t.replace("\n",nl))
def rem(t,a,b,k=1): assert t.count(a)==k,(t.count(a),a[:90]); return t.replace(a,b)
t,nl=lit("pieces_capot.py")
t=rem(t,"(10.6, 16.28, -.32), (12.5, 15.67, .15), (14.2, 14.91, .27), (15.85, 14.43, .21), (17.42, 14.27, .16), (18.95, 14.49, .12), (20.1, 15.2, .04),","(10.6, 16.28, -.40), (12.5, 15.67, -.17), (14.2, 14.86, -.15), (15.85, 14.30, -.15), (17.42, 14.20, -.09), (18.95, 14.47, -.02), (20.1, 15.2, 0),")
t=rem(t,"-1: ([0, 1, 2.5, 5, 7.5, 10, 14, 19, 26], [4.45, 4.38, 3.75, 3.63, 3.57, 3.48, 3.24, 2.98, 2.8])","-1: ([0, 1, 2.5, 5, 7.5, 10, 14, 19, 26], [4.45, 4.38, 3.62, 3.35, 3.32, 3.35, 3.24, 2.98, 2.8])")
ecrit("pieces_capot.py",t,nl); print("ok")
