import sys,re
try:
    import fitz
except ImportError:
    fitz=None
T="C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/"
def txt(f):
    if fitz:
        d=fitz.open(T+f); return [p.get_text() for p in d]
    from pypdf import PdfReader
    return [p.extract_text() or "" for p in PdfReader(T+f).pages]
for f,n in (("webfetch-1798047891087-nbzgzx.pdf",5200),("webfetch-1798048019035-k0l9qh.pdf",2600)):
    P=txt(f); print("=====",f,len(P),"pages"); print("\n".join(P)[:n])
P=txt("webfetch-1798048382176-so6ktl.pdf"); print("===== TL",len(P),"pages")
for i,p in enumerate(P):
    if re.search(r"15/32|bushing|lever",p,re.I) and re.search(r"dimension|mm|DIA",p):
        print("--- page",i+1); print(re.sub(r"\n+"," | ",p)[:1500])
        if i>6: break
