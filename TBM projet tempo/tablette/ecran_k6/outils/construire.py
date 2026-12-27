# Assemble les morceaux du source, la silhouette et les tableaux du manuel en TBM960_Tablette.js.
# Le fichier livre est en ASCII pur : les accents des textes deviennent des echappements \uXXXX (meme regle que l'ecran du poste).
# Usage : construire.py [--sortie=fichier.js]     --sortie= : ecrit ailleurs, pour essayer sans toucher au fichier livre
# Rien n'est ecrit si node trouve une faute de syntaxe (par exemple deux morceaux qui declarent le meme nom : tous partagent une seule fonction).
import json, os, pathlib, re, shutil, subprocess, sys
ICI = pathlib.Path(__file__).resolve().parent; S = ICI.parent / "source"
MORCEAUX = ("1_base.js", "2_calculs.js", "2b_simbrief.js", "2c_pistes.js", "2d_vol.js", "3a_saisie.js", "3_pages.js", "3b_vol.js", "3c_perfs.js", "3d_reglages.js", "3e_moteur_vif.js", "4_instrument.js")
options = sys.argv[1:]; inconnues = [o for o in options if not re.match(r"--sortie=.", o)]
if inconnues: sys.exit("option inconnue : " + " ".join(inconnues))
sortie = next((pathlib.Path(o[len("--sortie="):]) for o in options if o.startswith("--sortie=")), ICI.parent / "TBM960_Tablette.js")
t = "".join(x if x.endswith("\n") else x + "\n" for x in ((S / n).read_text(encoding="utf-8-sig") for n in MORCEAUX))
m = json.load(open(ICI / "perfs_manuel.json", encoding="utf-8"))
man = dict(decollage=[dict(lb=d["lb"], sep=d["separateur"], vr=d["vr"], v50=d["v50"], alt=d["alt"], isa=d["isa"], trq=d["trq"], roulage=d["roulage"], d50=d["d50"]) for d in sorted(m["decollage"], key=lambda d: (d["separateur"], d["lb"]))],
           montee=[dict(lb=x["lb"], alt=x["alt"], isa=m["montee"]["isa"], vz=x["vz"]) for x in sorted(m["montee"]["masses"], key=lambda x: x["lb"])],
           remise=[dict(lb=g["lb"], ias=g["ias"], alt=g["alt"], isa=g["isa"], vz=g["vz"]) for g in sorted(m["remise"], key=lambda g: g["lb"])],
           atterrissage=[dict(lb=a["lb"], vapp=a["vapp"], vtoucher=a["vtoucher"], alt=a["alt"], isa=a["isa"], roulage=a["roulage"], d50=a["d50"]) for a in sorted(m["atterrissage"], key=lambda a: a["lb"])])
js = lambda o: re.sub(r'"(\w+)":', r"\1: ", json.dumps(o, separators=(", ", ":")))
sil = json.load(open(ICI / "silhouette.json"))
def liste(nom): return "\t\t" + nom + ": [\n" + ",\n".join("\t\t\t" + js(x) for x in man[nom]) + "\n\t\t]"
for cle, val in (("SILHOUETTE", "{\n" + ",\n".join("\t\t%s: %s" % (k, json.dumps(v)) for k, v in sil.items() if k != "parebrise") + "\n\t}"), ("MANUEL", "{\n" + ",\n".join(liste(k) for k in man) + "\n\t}")):
    assert t.count("/*%s*/null" % cle) == 1; t = t.replace("/*%s*/null" % cle, val)
hors = sorted({c for c in t if ord(c) > 255} | {m for m in re.findall(r"\\u([0-9a-f]{4})", t) if int(m, 16) > 255})
if hors: sys.exit("caracteres absents de la police : %s" % hors)
t = "".join(c if ord(c) < 128 else "\\u%04x" % ord(c) for c in t)
if shutil.which("node"):
    faute = subprocess.run([shutil.which("node"), "--check", "-"], input=t, capture_output=True, text=True, encoding="utf-8")
    if faute.returncode: sys.exit("faute de syntaxe, rien n'est ecrit :\n" + "\n".join(l[:200] for l in faute.stderr.strip().split("\n")[:6]))
else: print("attention : node absent, syntaxe non verifiee")
for n in ("TBM960_Tablette.html", "TBM960_Tablette.css"): (ICI.parent / n).read_text(encoding="ascii")
neuf = sortie.with_name(sortie.name + ".neuf"); neuf.write_text(t, encoding="ascii", newline="\n"); os.replace(neuf, sortie)
print(sortie.name, len(t), "octets,", t.count("\n"), "lignes ;", len(MORCEAUX), "morceaux")
if sortie == ICI.parent / "TBM960_Tablette.js":      # memes fichiers pour le cockpit d'essai, dont les pages sont sous Rays/TBM960C
    essai = ICI.parent / "pour_cockpit_essai"; essai.mkdir(exist_ok=True)
    for e in ("html", "css", "js"): (essai / ("TBM960_Tablette." + e)).write_text(re.sub(r"Rays/TBM960/(Tablette|Ecran)/", r"Rays/TBM960C/\1/", (ICI.parent / ("TBM960_Tablette." + e)).read_text(encoding="ascii")), encoding="ascii", newline="\n")
    print("pour_cockpit_essai refait")
