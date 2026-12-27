import pathlib, os
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
def retouche(nom, liste):
    f = S / nom; t = f.read_text(encoding="utf-8")
    for a, b in liste:
        assert t.count(a) == 1, (nom, t.count(a), a[:110]); t = t.replace(a, b)
    n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("source/2d_vol.js", [
 ("""			const b = F.piste, c = p ? null : this.conseiller(terrain, F);
			b.terrain = terrain; b.icao = terrain.icao; b.source = source; b.conseil = c ? dit : "";
			this.poserPiste(F, p || c.p);
			this.dire(b, dit + (c ? ", " + c.pourquoi : ""), "leg");
			this.airSuit(F);
		}
""", """			const b = F.piste;
			b.terrain = terrain; b.icao = terrain.icao; b.source = source; b.conseil = p ? "" : dit;
			this.poserPiste(F, p || terrain.pistes[0]);
			this.dire(b, dit, "leg");
			this.airSuit(F);
			this.reconseiller(F);
		}
"""),
 ("""			const a = F.air, vent = connu(a.de) && a.vent >= 5 && !a.variable;
""", """			/* le vent d'un autre terrain ne conseille rien */
			const a = F.air, vent = connu(a.de) && a.vent >= 5 && !a.variable && !a.composantes && (a.source === "main" || !a.icao || a.icao === terrain.icao);
"""),
])
retouche("essai/verifie_vol.js", [("G.resultat().alt, 5230 + (1013.25 - 1021) * 28, 40);", "G.resultat().alt, G.ici.piste.altitude + (1013.25 - 1021) * 27.3, 5);")])
