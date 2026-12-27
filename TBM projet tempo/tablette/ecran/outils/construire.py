# Assemble les quatre morceaux du source, la silhouette et les tableaux du manuel en TBM960_Tablette.js.
# Le fichier livre est en ASCII pur : les accents des textes deviennent des echappements \uXXXX (meme regle que l'ecran du poste).
import json, pathlib, re, sys
ICI = pathlib.Path(__file__).resolve().parent; S = ICI.parent / "source"
t = "".join((S / n).read_text(encoding="utf-8") for n in ("1_base.js", "2_calculs.js", "3_pages.js", "4_instrument.js"))
m = json.load(open(ICI / "perfs_manuel.json", encoding="utf-8"))
man = dict(decollage=[dict(lb=d["lb"], sep=d["separateur"], vr=d["vr"], v50=d["v50"], alt=d["alt"], isa=d["isa"], trq=d["trq"], roulage=d["roulage"], d50=d["d50"]) for d in sorted(m["decollage"], key=lambda d: (d["separateur"], d["lb"]))],
           montee=[dict(lb=x["lb"], alt=x["alt"], isa=m["montee"]["isa"], vz=x["vz"]) for x in sorted(m["montee"]["masses"], key=lambda x: x["lb"])],
           atterrissage=[dict(lb=a["lb"], vapp=a["vapp"], vtoucher=a["vtoucher"], alt=a["alt"], isa=a["isa"], roulage=a["roulage"], d50=a["d50"]) for a in sorted(m["atterrissage"], key=lambda a: a["lb"])])
js = lambda o: re.sub(r'"(\w+)":', r"\1: ", json.dumps(o, separators=(", ", ":")))
sil = json.load(open(ICI / "silhouette.json"))
def liste(nom): return "\t\t" + nom + ": [\n" + ",\n".join("\t\t\t" + js(x) for x in man[nom]) + "\n\t\t]"
for cle, val in (("SILHOUETTE", "{\n" + ",\n".join("\t\t%s: %s" % (k, json.dumps(v)) for k, v in sil.items() if k != "parebrise") + "\n\t}"), ("MANUEL", "{\n" + ",\n".join(liste(k) for k in man) + "\n\t}")):
    assert t.count("/*%s*/null" % cle) == 1; t = t.replace("/*%s*/null" % cle, val)
hors = sorted({c for c in t if ord(c) > 255} | {m for m in re.findall(r"\\u([0-9a-f]{4})", t) if int(m, 16) > 255})
if hors: sys.exit("caracteres absents de la police : %s" % hors)
t = "".join(c if ord(c) < 128 else "\\u%04x" % ord(c) for c in t)
(ICI.parent / "TBM960_Tablette.js").write_text(t, encoding="ascii", newline="\n")
for n in ("TBM960_Tablette.html", "TBM960_Tablette.css"): (ICI.parent / n).read_text(encoding="ascii")
print("TBM960_Tablette.js", len(t), "octets,", t.count("\n"), "lignes")
