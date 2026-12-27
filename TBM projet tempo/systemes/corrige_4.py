import re, os, json
p = "H:/TBM 980/TBM 960/TBM projet tempo/helice5/ecrit_helice.py"; s = open(p, encoding="utf-8").read()
if "density_on_torque_table" not in s:
    a = ' "torque_automatic_limit"'; assert s.count(a) == 1
    s = s.replace(a, ' "density_on_torque_table": ("0.000225:0, 0.000587:0.6, 0.000857:0.92, 0.000889:0.96, 0.000922:0.99, 0.000957:1, 0.000992:1, 0.002377:1", "la meme table est dans systemes/source.py : le FADEC en deduit le Ng a commander"),\n' + a); open(p, "w", encoding="utf-8").write(s)
print("ok")
