s=open("forme_v3.py",encoding="utf-8").read()
i=s.index("# ------------------------------------------------------------ les deux rives"); j=s.index('if __name__ == "__main__":')
neuf=open("reprise/forme_corps.py",encoding="utf-8").read()
open("forme.py","w",encoding="utf-8").write(s[:i]+neuf+s[j:].replace('float(sys.argv[1]) if len(sys.argv) > 1 else .02','float(sys.argv[1]) if len(sys.argv) > 1 else .4'))
