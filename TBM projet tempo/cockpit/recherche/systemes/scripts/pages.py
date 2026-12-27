# Lit des pages du manuel en remettant les mots par lignes (utile pour les tableaux)
import sys, warnings; warnings.filterwarnings("ignore"); import fitz
PDF="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf"
def page_lignes(doc,n,tol=3.0):
    p=doc[n-1]
    mots=p.get_text("words")
    # regroupe par ligne (y du bas)
    lignes=[]
    for w in sorted(mots,key=lambda w:(round((w[1]+w[3])/2,1),w[0])):
        yc=(w[1]+w[3])/2
        for l in lignes:
            if abs(l[0]-yc)<=tol:
                l[1].append(w);break
        else:
            lignes.append([yc,[w]])
    out=[]
    for yc,ws in sorted(lignes,key=lambda l:l[0]):
        ws.sort(key=lambda w:w[0])
        s="";xprec=None
        for w in ws:
            if xprec is not None:
                gap=w[0]-xprec
                s+= "  |  " if gap>14 else " "
            s+=w[4];xprec=w[2]
        out.append(s)
    return out
if __name__=="__main__":
    doc=fitz.open(PDF)
    plages=sys.argv[1:]
    for pl in plages:
        if "-" in pl:
            a,b=pl.split("-");r=range(int(a),int(b)+1)
        else: r=[int(pl)]
        for n in r:
            print(f"===== p{n} =====")
            for l in page_lignes(doc,n):
                if l.startswith("PIM - DO NOT USE"): continue
                print(l)
