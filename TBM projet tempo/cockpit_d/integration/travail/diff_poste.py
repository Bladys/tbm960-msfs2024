import re,html,difflib,sys
V=open("avion/projet/model/TBM960_POSTE.xml",encoding="utf-8").read(); N=open("cockpit_d/integration/projet/model/TBM960_COCKPIT.xml",encoding="utf-8").read()
P=r"\t\t<Component ID=\"([^\"]+)\">(.*?)\n\t\t</Component>\n"
C=dict(re.findall(P,V,re.S)); K=dict(re.findall(P,N,re.S))
def feuilles(t):
    """(balise, texte) dans l'ordre, sans commentaires ni blancs"""
    t=re.sub(r"<!--.*?-->","",t,flags=re.S); return [(a+(" "+b.strip() if a=="UseTemplate" else ""),re.sub(r"\s+"," ",html.unescape(c)).strip()) for a,b,c in re.findall(r"<(\w+)([^<>]*)>([^<]*)",t) if c.strip() or a=="UseTemplate"]
def diff(c):
    a,b=feuilles(C[c]),feuilles(K[c]); A,B=[" = ".join(x) for x in a],[" = ".join(x) for x in b]; s=[l for l in difflib.unified_diff(A,B,lineterm="",n=0) if not l.startswith(("---","+++","@@"))]
    print("=====",c,"identique" if not s else ""); [print("  ",l[:int(sys.argv[1])]) for l in s]
if __name__=="__main__":
    for c in sys.argv[2:] or [c for c in C if c in K]: diff(c)
