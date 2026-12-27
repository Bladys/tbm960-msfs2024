# constat 12 : arrondi bas rentre vers a -36, vis basses
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/capot_dehors/src/"
def lit(n): t=open(D+n,encoding="utf-8",newline="").read(); return t.replace("\r\n","\n"),("\r\n" if "\r\n" in t else "\n")
def ecrit(n,t,nl): open(D+n,"w",encoding="utf-8",newline="").write(t.replace("\n",nl))
def rem(t,a,b,k=1): assert t.count(a)==k,(t.count(a),a[:90]); return t.replace(a,b)
t,nl=lit("pieces_capot.py")
t=rem(t,"(17.65, -15.40), (17.25, -18.1), (16.1, -21.4), (12.9, -23.25)),","(17.65, -15.40), (17.10, -18.1), (15.65, -21.0), (12.69, -23.19)),")
t=rem(t,"(18.3, -16.40), (17.6, -19.0), (16.4, -21.5), (13.4, -23.35)),","(18.3, -16.40), (17.40, -19.0), (15.80, -20.97), (13.12, -23.27)),      # [P] arrondi bas rentre de 0,55 in : vis basses du joint avant, triangulees sur cinq photos")
t=rem(t,"(19.95, -16.4), (18.75, -19.0), (16.9, -21.5), (13.7, -23.40)),","(19.95, -16.4), (18.64, -19.0), (16.57, -21.21), (13.55, -23.36)),")
t=rem(t,"for y in (-7.68, -15.10, -21.3):","for y in (-7.68, -15.10, -21.77):")
ecrit("pieces_capot.py",t,nl); print("ok")
