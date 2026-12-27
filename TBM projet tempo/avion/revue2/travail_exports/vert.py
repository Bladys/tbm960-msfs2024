import re,json
src=open('pilote.py',encoding='utf-8').read()
print(re.findall(r"haut.*",src)[:5])
