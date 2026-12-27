import pathlib, os
f = pathlib.Path(__file__).resolve().parent.parent / "ecran2" / "essai" / "verifie_vol.js"; t = f.read_text(encoding="utf-8")
a = """
console.log(faits + " controles, " + faux"""
assert t.count(a) == 1
t = t.replace(a, """
/* l'air suit le terrain : jamais l'altitude-pression ni le vent d'un autre terrain sans le dire */
partie = "air et terrain";
{
	const LOIN = { icao: "XCRT", nom: "Loin", lat: 45, lon: 2, altitude: 5200, fermees: [], pistes: [piste("14", 140, 6000, { altitude: 5230, pente: 0 }), piste("32", 320, 6000, { altitude: 5170, pente: 0 })] };
	O.Terrains.charger = (i, f) => f({ erreur: "", terrain: i === "XCRT" ? LOIN : TERRAIN });
	let retenu = null; O.Terrains.metar = (i, f) => { retenu = f; };
	const F = new O.Fiches(avion()); F.airSim(); F.pisteSim(); egal("sur place : l'air de l'avion garde le nom du terrain", [F.ici.air.icao, F.ici.air.autour], ["LFBT", true]);
	F.pisteCode("XCRT"); egal("terrain lointain : l'air de l'avion est retire", [F.ici.air.vent, F.ici.air.temp, F.ici.air.qnh, F.ici.air.altP, F.ici.air.directe], [null, null, null, null, false]);
	egal("en attendant : il manque l'air", Array.from(F.resultat().manque), ["wind", "temperature", "QNH"]); egal("piste la plus longue, sans vent", [F.ici.piste.nom, F.ici.piste.dit], ["14", "Your choice, longest"]);
	retenu({ erreur: "", metar: O.lireMetar("XCRT 241730Z 32015KT 9999 02/M01 Q1013") }); egal("METAR recu : la piste conseillee suit le vent", [F.ici.piste.nom, F.ici.piste.dit, F.ici.air.vent], ["32", "Your choice, best for the wind", 15]);
	pres("altitude-pression de ce terrain", F.resultat().alt, 5170, 15);
	F.choisirPiste(LOIN.pistes[0]); F.airSim(); retenu({ erreur: "", metar: O.lireMetar("XCRT 241800Z 32015KT 9999 02/M01 Q1013") }); egal("piste choisie par le pilote : elle ne bouge plus", F.ici.piste.nom, "14");
	F.pisteCode("LFBT"); egal("retour sur place : l'air de l'avion revient", [F.ici.air.autour, F.ici.air.altP, F.ici.air.vent], [true, 1050, 11]);
	F.pisteCode("XCRT"); retenu({ erreur: "No METAR for XCRT", metar: null }); egal("pas de METAR : rien d'invente", [F.ici.air.vent, F.ici.air.dit, F.resultat().manque.length], [null, "No METAR for XCRT", 3]);
	const G = new O.Fiches(avion()); G.airSim(); G.pisteSim(); G.pas("vent", 1); G.pisteCode("XCRT"); egal("air retouche a la main, autre terrain : garde, avec son altitude-pression a lui", [G.ici.air.source, G.ici.air.vent, G.ici.air.directe], ["main", 12, false]); pres("altitude-pression d'apres la piste et le QNH", G.resultat().alt, 5230 + (1013.25 - 1021) * 28, 40);
	const H = new O.Fiches(avion()); H.airSim(); H.pisteSim(); H.fixer("altP", 3000); H.pisteCode("XCRT"); pres("altitude-pression tapee : gardee partout", H.resultat().alt, 3000, 0);
	const K = new O.Fiches(avion()); K.airSim(); K.pisteSim(); K.fixer("vent", 9); K.pisteCode("XCRT"); K.airSim(); egal("saisie gardee tant que le METAR n'est pas la", K.ici.air.vent, 9); retenu({ erreur: "No METAR for XCRT", metar: null }); egal("et s'il n'y en a pas", [K.ici.air.vent, K.ici.air.source], [9, "main"]);
}

console.log(faits + " controles, " + faux""")
n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f)
