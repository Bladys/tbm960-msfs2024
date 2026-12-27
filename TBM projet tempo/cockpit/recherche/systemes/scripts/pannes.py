# Titre de page + phrase "Indicates ..." / "Symptoms" + premieres actions, sections 3 et 3A
import re
base = r"H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/systemes/txt/"
for f in ("s3_urgences.txt","s3a_anormal.txt"):
    pages = re.split(r"=+ p(\d+) =+\n", open(base+f,encoding="utf-8").read())
    for i in range(1,len(pages),2):
        p=int(pages[i]); t=[re.sub(r"\s+"," ",l).strip() for l in pages[i+1].split("\n") if l.strip()]
        if p<106 or (p>181 and p<189): continue
        if f=="s3a_anormal.txt" and 209<=p<=234: continue
        if f=="s3_urgences.txt" and (148<=p<=151 or 162<=p<=171): continue
        titre=" ".join(t[:2])[:110]
        txt=" ".join(t)
        m=re.search(r"(Indicates.*?\.)(?= [A-Z0-9►]|$)",txt)
        s=re.search(r"(Symptoms?:.*?)(?= 1 - )",txt)
        acts=[re.sub(r"\.{3,}"," -> ",a)[:75] for a in t if re.match(r"^\d+ - ",a)]
        print(f"p{p} | {titre} | {(m.group(1) if m else '')[:260]} | {(s.group(1) if s else '')[:200]} | "+" ; ".join(acts)[:620])
