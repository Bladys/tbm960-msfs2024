B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/src/"
class Ed:
    """Remplacements exacts dans un fichier de src, en gardant ses fins de ligne."""
    def __init__(s,f): s.f=B+f; b=open(s.f,"rb").read(); s.c=b"\r\n" in b; s.t=b.decode("utf-8").replace("\r\n","\n")
    def r(s,a,n,nb=1):
        assert s.t.count(a)==nb,(s.f,s.t.count(a),a[:90]); s.t=s.t.replace(a,n)
    def fin(s): open(s.f,"wb").write((s.t.replace("\n","\r\n") if s.c else s.t).encode("utf-8")); print("ok",s.f)
