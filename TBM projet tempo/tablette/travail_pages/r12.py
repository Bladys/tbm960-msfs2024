import pathlib, os
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
def retouche(nom, liste):
    f = S / nom; t = f.read_text(encoding="utf-8")
    for a, b in liste:
        assert t.count(a) == 1, (nom, t.count(a), a[:110]); t = t.replace(a, b)
    n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("source/2d_vol.js", [
 ("""			if (cle === "de") { this.ici.air.variable = false; if (!connu(this.ici.air.vent)) { this.ici.air.vent = 0; } }
""", """			/* ce qui n'est pas saisi reste inconnu : ni vent calme ni travers nul suppose */
			if (cle === "de") { this.ici.air.variable = false; }
"""),
 ("""			if (cle === "axe" && !connu(this.ici.air.travers)) { this.ici.air.travers = 0; }
			this.version++;
		}
""", """			this.version++;
			if (cle === "de" || cle === "vent") { this.reconseiller(this.ici); }
		}
"""),
 ("""if (oui) { a.axe = w.axe === null ? 0 : Math.round(w.axe); a.travers = w.travers === null ? 0 : Math.round(w.travers); } else { a.variable = false; if (!connu(a.vent)) { a.vent = 0; } } this.version++; }""",
  """if (oui) { a.axe = w.axe === null ? null : Math.round(w.axe); a.travers = w.travers === null ? null : Math.round(w.travers); } else { a.variable = false; } this.version++; }"""),
 ("""			if (w.axe === null) { manque.push(connu(a.vent) ? "runway heading" : "wind"); }
""", """			if (w.axe === null) { manque.push(a.composantes ? "headwind" : connu(a.vent) ? "runway heading" : connu(a.de) ? "wind speed" : "wind"); }
"""),
])
retouche("source/3c_perfs.js", [
 (""": a.vent === 0 ? "calm" : RIEN, connu(a.vent) ? "blanc" : "ambre");""", """: a.vent === 0 ? "calm" : RIEN, variable || connu(a.de) || a.vent === 0 ? "blanc" : "ambre");"""),
 ("""(x < 0 ? ", tail" : "")), a.axe < 0 ? "ambre" : "blanc");""", """(x < 0 ? ", tail" : "")), !connu(a.axe) || a.axe < 0 ? "ambre" : "blanc");"""),
 ("""			this.dVent[3].v.mettre(ou(a.travers, x => Math.round(x) + " kt"), "blanc");""", """			this.dVent[3].v.mettre(ou(a.travers, x => Math.round(x) + " kt"), connu(a.travers) ? "blanc" : "ambre");"""),
 ("""			if (variable) { N.push(["Variable wind: counted as full tailwind", "leg"]); }
""", """			if (variable) { N.push(["Variable wind: counted as full tailwind", "leg"]); }
			else if (!a.composantes && a.vent > 0 && !connu(a.de)) { N.push(["No wind direction: counted as full tailwind", "ambre"]); }
			if (a.composantes && connu(a.axe) && !connu(a.travers)) { N.push(["Crosswind not entered: not checked", "ambre"]); }
"""),
])
retouche("essai/etats.js", [
 ("""	perf("juste", async E => { await E.appuyer("perfs-longueur"); await E.taper("2700"); await E.appuyer("clavier-ok"); });
""", """	/* une piste a peine plus longue que la distance pour 50 ft : marge sous 15 % */
	perf("juste", async E => { await E.appuyer("perfs-longueur"); await E.taper(BANC.i.V.unites & 4 ? "600" : "1950"); await E.appuyer("clavier-ok"); });
	perf("vent-partiel", async E => { await E.appuyer("perfs-terrain"); await E.taper("XCRT"); await E.appuyer("clavier-ok"); await BANC.attendre(1500); await E.appuyer("perfs-air-source-1", "perfs-de"); await E.taper("320"); await E.appuyer("clavier-ok"); });
	perf("travers-absent", async E => { await E.appuyer("perfs-terrain"); await E.taper("XCRT"); await E.appuyer("clavier-ok"); await BANC.attendre(1500); await E.appuyer("perfs-vent", "clavier-autre"); await E.taper("8"); await E.appuyer("clavier-ok", "perfs-temp-plus", "perfs-qnh-plus"); });
"""),
])
retouche("essai/verifie_vol.js", [
 ("""
console.log(faits + " controles, " + faux""", """
/* rien n'est suppose : une valeur qui n'est pas saisie manque, et c'est dit ; la piste conseillee suit le vent tape */
partie = "saisie partielle";
{
	const LOIN = { icao: "XCRT", nom: "Loin", lat: 45, lon: 2, altitude: 5200, fermees: [], pistes: [piste("14", 140, 6000, { altitude: 5230, pente: 0 }), piste("32", 320, 6000, { altitude: 5170, pente: 0 })] };
	O.Terrains.charger = (i, f) => f({ erreur: "", terrain: LOIN }); O.Terrains.metar = (i, f) => f({ erreur: "No METAR for XCRT", metar: null });
	const F = new O.Fiches(avion()); F.pisteCode("XCRT"); F.airSim(); F.fixer("temp", 10); F.fixer("qnh", 1013);
	egal("aucun vent", [F.ici.piste.nom, Array.from(F.resultat().manque)], ["14", ["wind"]]);
	F.fixer("de", 320); egal("direction seule : la force manque", [F.ici.air.vent, Array.from(F.resultat().manque), F.ici.piste.nom], [null, ["wind speed"], "14"]);
	F.etatPiste(-1); while (F.ici.piste.etat !== O.MOUILLEE) { F.etatPiste(-1); }
	F.fixer("vent", 9); egal("force tapee : la piste conseillee suit, l'etat choisi reste", [F.ici.piste.nom, F.ici.piste.dit, F.ici.piste.etat], ["32", "Your choice, best for the wind", O.MOUILLEE]); pres("vent de face", F.resultat().w.axe, 9, 0.01);
	F.choisirPiste(LOIN.pistes[0]); F.fixer("vent", 12); egal("piste choisie par le pilote : le vent tape ne la change plus", F.ici.piste.nom, "14"); pres("vent arriere", F.resultat().w.axe, -12, 0.01);
	const G = new O.Fiches(avion()); G.pisteCode("XCRT"); G.airSim(); G.fixer("temp", 10); G.fixer("qnh", 1013); G.fixer("vent", 9); egal("force seule : au plus prudent, plein arriere", [G.ici.air.de, G.resultat().w.axe], [null, -9]);
	const H = new O.Fiches(avion()); H.pisteCode("XCRT"); H.airSim(); H.fixer("temp", 10); H.fixer("qnh", 1013); H.composantes(true); egal("composantes sans vent connu : rien d'invente", [H.ici.air.axe, H.ici.air.travers, Array.from(H.resultat().manque)], [null, null, ["headwind"]]);
	H.fixer("axe", 8); const r = H.resultat(); egal("vent de face seul : calcule, le travers reste inconnu", [r.manque.length, r.w.axe, r.w.travers, !!r.R && !r.R.refus], [0, 8, null, true]);
	H.composantes(false); egal("retour a la direction et a la force : toujours inconnues", [H.ici.air.de, H.ici.air.vent, Array.from(H.resultat().manque)], [null, null, ["wind"]]);
}

console.log(faits + " controles, " + faux"""),
])
