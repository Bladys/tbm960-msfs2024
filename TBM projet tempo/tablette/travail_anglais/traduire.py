# Passe en anglais les quatre morceaux de la tablette, depuis la copie francaise de avant/.
# Chaque remplacement est exact et compte : un texte absent ou en trop arrete tout, rien n'est ecrit.
# Deja applique le 24/12/2026 : la reference est maintenant ecran2/source. Un morceau modifie depuis n'est jamais ecrase : le script s'arrete.
import os, pathlib, sys
ICI = pathlib.Path(__file__).resolve().parent
AVANT, SOURCE = ICI / "avant", ICI.parent / "ecran2" / "source"
T = {}

# ------------------------------------------------------------------------------------------------ 1_base.js
T["1_base.js"] = [
(r''' * Ecrit en JavaScript ES2017 au plus (moteur Coherent GT) ; aucun accent brut dans le fichier livre.
''', r''' * Ecrit en JavaScript ES2017 au plus (moteur Coherent GT) ; aucun accent brut dans le fichier livre.
 * Tout ce qui s'affiche est en anglais, avec les mots du manuel officiel (PIM TBM 960) ; les commentaires et les noms du code restent en francais.
'''),
(r'''	/* 12340 donne "12 340" */
''', r'''	/* nombres a l'anglaise : 12340 donne "12,340" */
'''),
(r'''		const n = Math.abs(Math.round(x)), m = Math.floor(n / 1000), r = n - m * 1000;
		const s = m > 0 ? m + " " + (r < 10 ? "00" : r < 100 ? "0" : "") + r : String(r);
''', r'''		const n = Math.abs(Math.round(x)), s = String(n).replace(/\B(?=(\d{3})+$)/g, ",");
'''),
(r'''	/* nombre a virgule, sans "-0,0" */
	function dec(x, n) {
		const s = x.toFixed(n);
		return (Number(s) === 0 ? (0).toFixed(n) : s).replace(".", ",");
	}
''', r'''	/* n chiffres apres le point, milliers separes, sans "-0.0" : 1284.72 donne "1,284.7" */
	function dec(x, n) {
		const s = Math.abs(x).toFixed(n), p = s.indexOf(".");
		return (x < 0 && Number(s) > 0 ? "-" : "") + milliers(Number(p < 0 ? s : s.slice(0, p))) + (p < 0 ? "" : s.slice(p));
	}
'''),
(r'''	/* heures en "3 h 05" */
''', r'''	/* heures en "3h05" */
'''),
(r'''		return Math.floor(m / 60) + " h " + deux(m % 60);
''', r'''		return Math.floor(m / 60) + "h" + deux(m % 60);
'''),
(r'''	/* 1284.72 donne "1 284,7 h" */
	function compteur(h) { const d = Math.floor(h * 10 + 1e-6); return milliers(Math.floor(d / 10)) + "," + d % 10 + " h"; }
''', r'''	/* compteur d'heures, jamais arrondi vers le haut : 1284.79 donne "1,284.7 h" */
	function compteur(h) { const d = Math.floor(h * 10 + 1e-6); return milliers(Math.floor(d / 10)) + "." + d % 10 + " h"; }
'''),
(r'''console.error("TBM960_Tablette, lecture de " + d[0] + " : " + e);''', r'''console.error("TBM960_Tablette, reading " + d[0] + ": " + e);'''),
(r'''			console.error("TBM960_Tablette, " + nom + " : " + e);
''', r'''			console.error("TBM960_Tablette, writing " + nom + ": " + e);
'''),
]

# ------------------------------------------------------------------------------------------------ 2_calculs.js
T["2_calculs.js"] = [
(r'''nom: "Pilote", bras''', r'''nom: "Pilot", bras'''),
(r'''nom: "Copilote", bras''', r'''nom: "Copilot", bras'''),
(r'''nom: "Mil. gauche", bras''', r'''nom: "Mid left", bras'''),
(r'''nom: "Mil. droit", bras''', r'''nom: "Mid right", bras'''),
(r'''nom: "Arr. gauche", bras''', r'''nom: "Rear left", bras'''),
(r'''nom: "Arr. droit", bras''', r'''nom: "Rear right", bras'''),
(r'''nom: "Soute arri\u00e8re", bras''', r'''nom: "AFT baggage", bras'''),
(r'''nom: "Coffre avant", bras''', r'''nom: "FWD baggage", bras'''),
(r'''r.push("Trop lourd de " + masse(C.total - maxi));''', r'''r.push("Overweight by " + masse(C.total - maxi));'''),
(r'''r.push("Sans carburant : trop lourd de " + masse(C.sans - MASSES.sansCarburant));''', r'''r.push("Over max zero fuel weight by " + masse(C.sans - MASSES.sansCarburant));'''),
(r'''? "Trop lourd pour ce centrage" : "Centrage trop avant"''', r'''? "Too heavy for this C.G." : "C.G. too far forward"'''),
(r'''r.push("Centrage trop arri\u00e8re");''', r'''r.push("C.G. too far aft");'''),
(r'''r.push("R\u00e9servoirs vides : centrage trop avant");''', r'''r.push("Zero fuel C.G. too far forward");'''),
(r'''r.push("R\u00e9servoirs vides : centrage trop arri\u00e8re");''', r'''r.push("Zero fuel C.G. too far aft");'''),
(r'''[["Dure et s\u00e8che", 1], ["Herbe dure", 1.07], ["Herbe courte", 1.1], ["Dure, mouill\u00e9e", 1.15], ["Herbe haute", 1.25], ["Glissante", 1.3]]''',
 r'''[["Hard, dry", 1], ["Hard grass", 1.07], ["Short grass", 1.1], ["Wet", 1.15], ["High grass", 1.25], ["Slippery", 1.3]]'''),
(r'''"Masse au-dessus du tableau (" + masse(der.lb) + ")"''', r'''"Weight above table limit (" + masse(der.lb) + ")"'''),
(r'''"Altitude au-dessus du tableau (" + milliers''', r'''"Altitude above table limit (" + milliers'''),
(r'''"Trop chaud pour le tableau (ISA +"''', r'''"Too hot for the table (ISA +"'''),
(r'''"Pas de tableau avec le s\u00e9parateur d'inertie"''', r'''"No manual table with INERT SEP on"'''),
(r'''	/* messages du contrat : texte de l'avion par niveau (2 ambre, 3 rouge, 1 blanc) et sens en francais [O 3.12] */
''', r'''	/* messages du contrat : texte de l'avion par niveau (2 ambre, 3 rouge, 1 blanc) et sens en clair [O 3.3, 3A.3, 3A.12.22 et 4.4] */
'''),
(r'''s: "Temp\u00e9rature de turbine trop haute"''', r'''s: "Interturbine temperature too high"'''),
(r'''s: "Ng au-dessus de la limite"''', r'''s: "Ng above limit"'''),
(r'''s: "R\u00e9gime d'h\u00e9lice trop haut"''', r'''s: "Propeller RPM too high"'''),
(r'''s: "Pression d'huile hors limites"''', r'''s: "Oil pressure out of limits"'''),
(r'''s: "Temp\u00e9rature d'huile hors limites"''', r'''s: "Oil temperature out of limits"'''),
(r'''s: "D\u00e9faut de la r\u00e9gulation moteur"''', r'''s: "Engine control system fault"'''),
(r'''s: "Limaille dans l'huile"''', r'''s: "Metallic chips in the engine oil"'''),
(r'''s: "Protection moteur en action"''', r'''s: "FADEC is limiting engine power"'''),
(r'''s: "D\u00e9passement enregistr\u00e9"''', r'''s: "Exceedance recorded"'''),
(r'''s: "H\u00e9lice command\u00e9e \u00e0 2 000 tr/min"''', r'''s: "Propeller commanded to 2,000 RPM"'''),
(r'''s: "H\u00e9lice pas en drapeau"''', r'''s: "Propeller not feathered"'''),
(r'''s: "D\u00e9marrage interrompu"''', r'''s: "Engine start aborted"'''),
(r'''s: "H\u00e9lice tenue en drapeau"''', r'''s: "Propeller secured in feather"'''),
(r'''"PORTE OUVERTE", vol ? "Une porte est ouverte en vol" : "Une porte ou un coffre est ouvert"''', r'''"DOOR OPEN", vol ? "A door is open in flight" : "A door or exit is open"'''),
(r'''"CAPOT OUVERT", "Un capot moteur est ouvert"''', r'''"COWL OPEN", "An engine cowl is open"'''),
(r'''"CALES POS\u00c9ES", tourne ? "\u00c0 retirer avant de rouler" : "Cales devant les roues"''', r'''"CHOCKS IN PLACE", tourne ? "Remove before taxi" : "Wheels are chocked"'''),
(r'''"GROUPE DE PARC", tourne ? "\u00c0 d\u00e9brancher avant de rouler" : "Avion aliment\u00e9 par le groupe"''', r'''"GPU CONNECTED", tourne ? "Disconnect before taxi" : "Airplane powered by the GPU"'''),
(r'''"CARBURANT BAS", "Moins de " + volume(9) + " dans un r\u00e9servoir"''', r'''"FUEL LOW", "Less than " + volume(9) + " in one tank"'''),
(r'''"\u00c9CART CARBURANT", volume(Math.abs(V.gauche - V.droite)) + " entre les r\u00e9servoirs"''', r'''"FUEL IMBALANCE", volume(Math.abs(V.gauche - V.droite)) + " between tanks"'''),
(r'''"NIVEAU D'HUILE", "Compl\u00e9ter de " + huile(V.uHuile)''', r'''"OIL LEVEL", "Add " + huile(V.uHuile)'''),
(r'''"D\u00c9MARREUR", "Attendre " + chrono(V.attente) + " avant un essai"''', r'''"STARTER", "Wait " + chrono(V.attente) + " before next start"'''),
(r'''"Avion en vol : commande refus\u00e9e." : V.vsol > 0.5 ? "Avion en mouvement : arr\u00eatez-vous d'abord." : ""''', r'''"Airplane in flight: command refused." : V.vsol > 0.5 ? "Airplane moving: stop first." : ""'''),
(r'''"Moteur en marche : personne ne s'approche de l'h\u00e9lice."''', r'''"Engine running: keep clear of the propeller."'''),
(r'''"Le d\u00e9marreur tourne : personne ne s'approche de l'h\u00e9lice."''', r'''"Starter engaged: keep clear of the propeller."'''),
(r'''"L'h\u00e9lice tourne encore : attendez son arr\u00eat."''', r'''"Propeller still turning: wait for it to stop."'''),
(r'''	const porte = (nom, point, mots) => ({
		nom: nom, ouvrir: "Ouvrir", fermer: "Fermer", mots: mots || ["FERM\u00c9E", "OUVERTE"],''', r'''	const porte = (nom, point) => ({
		nom: nom, ouvrir: "Open", fermer: "Close", mots: ["CLOSED", "OPEN"],'''),
(r'''		nom: nom, ouvrir: "Ouvrir", fermer: "Fermer", mots: ["FERM\u00c9", "OUVERT"], pos: V => part(V[cle + "Pos"]),''', r'''		nom: nom, ouvrir: "Open", fermer: "Close", mots: ["CLOSED", "OPEN"], pos: V => part(V[cle + "Pos"]),'''),
(r'''"Remettez d'abord le bouchon d'huile."''', r'''"Refit the oil cap first."'''),
(r'''porte("Porte de cabine", 0)''', r'''porte("Cabin door", 0)'''),
(r'''porte("Porte pilote", 1)''', r'''porte("Pilot door", 1)'''),
(r'''porte("Coffre avant", 2, ["FERM\u00c9", "OUVERT"])''', r'''porte("FWD baggage door", 2)'''),
(r'''porte("Issue de secours", 3)''', r'''porte("Emergency exit", 3)'''),
(r'''capot("Capot gauche",''', r'''capot("Left engine cowl",'''),
(r'''capot("Capot droit",''', r'''capot("Right engine cowl",'''),
(r'''nom: "Cales de roue", ouvrir: "Poser", fermer: "Retirer", mots: ["RETIR\u00c9ES", "POS\u00c9ES"]''', r'''nom: "Wheel chocks", ouvrir: "Place", fermer: "Remove", mots: ["REMOVED", "IN PLACE"]'''),
(r'''V.sol < 0.5 ? "Avion en vol : commande refus\u00e9e." : oui ?''', r'''V.sol < 0.5 ? "Airplane in flight: command refused." : oui ?'''),
(r'''nom: "Groupe de parc", ouvrir: "Appeler", fermer: "Renvoyer", mots: ["ABSENT", "BRANCH\u00c9"]''', r'''nom: "Ground power unit", ouvrir: "Connect", fermer: "Disconnect", mots: ["NOT CONNECTED", "CONNECTED"]'''),
(r'''"Un groupe du simulateur est d\u00e9j\u00e0 branch\u00e9."''', r'''"A simulator GPU is already connected."'''),
(r'''nom: "Trappe d'oxyg\u00e8ne", ouvrir: "Ouvrir", fermer: "Fermer", mots: ["FERM\u00c9E", "OUVERTE"]''', r'''nom: "Oxygen service door", ouvrir: "Open", fermer: "Close", mots: ["CLOSED", "OPEN"]'''),
(r'''nom: "Huile moteur", bouton: "Remplir"''', r'''nom: "Engine oil", bouton: "Fill"'''),
(r'''V.uHuile < 0.05 ? "plein" : "- " + huile(V.uHuile)''', r'''V.uHuile < 0.05 ? "full" : "-" + huile(V.uHuile)'''),
(r'''nom: "Pneus  N / G / D", bouton: "Changer"''', r'''nom: "Tires  N / L / R", bouton: "Replace"'''),
(r'''nom: "Freins  G / D", bouton: "Changer"''', r'''nom: "Brakes  L / R", bouton: "Replace"'''),
(r'''nom: "Batterie", bouton: "Changer"''', r'''nom: "Battery", bouton: "Replace"'''),
(r'''nom: "D\u00e9marreur-g\u00e9n\u00e9ratrice", bouton: "Changer"''', r'''nom: "Starter generator", bouton: "Replace"'''),
(r'''nom: "Bougies d'allumage", bouton: "Changer"''', r'''nom: "Spark igniters", bouton: "Replace"'''),
(r'''nom: "Filtre \u00e0 carburant", bouton: "Changer"''', r'''nom: "Fuel filter", bouton: "Replace"'''),
(r'''nom: "Hydraulique, 100 h", bouton: "Visiter"''', r'''nom: "Hydraulics, 100 h", bouton: "Inspect"'''),
(r'''h < 1 ? "\u00e0 faire" : "dans " + h + " h"''', r'''h < 1 ? "due" : "in " + h + " h"'''),
(r'''nom: "Compresseur", bouton: "Laver"''', r'''nom: "Compressor", bouton: "Wash"'''),
(r'''nom: "Partie chaude", bouton: "Visiter"''', r'''nom: "Hot section", bouton: "Inspect"'''),
(r'''nom: "Bords d'attaque des pales", bouton: "R\u00e9parer"''', r'''nom: "Blade leading edges", bouton: "Repair"'''),
(r'''1: "Plein d'huile fait", 2: "Pneus remplac\u00e9s", 3: "Garnitures de frein remplac\u00e9es", 4: "Batterie remplac\u00e9e", 5: "D\u00e9marreur-g\u00e9n\u00e9ratrice remplac\u00e9", 6: "Bougies remplac\u00e9es",''',
 r'''1: "Engine oil filled", 2: "Tires replaced", 3: "Brake pads replaced", 4: "Battery replaced", 5: "Starter generator replaced", 6: "Spark igniters replaced",'''),
(r'''7: "Filtre \u00e0 carburant remplac\u00e9", 8: "Visite hydraulique faite", 9: "Compresseur lav\u00e9", 10: "Visite de la partie chaude faite", 11: "Bords d'attaque r\u00e9par\u00e9s",''',
 r'''7: "Fuel filter replaced", 8: "Hydraulic inspection done", 9: "Compressor washed", 10: "Hot section inspection done", 11: "Blade leading edges repaired",'''),
(r'''12: "D\u00e9passements effac\u00e9s", 13: "Avion remis \u00e0 neuf", 99: "Tout est remis \u00e0 z\u00e9ro"''', r'''12: "Exceedances cleared", 13: "Airplane restored to new", 99: "Everything reset to zero"'''),
]

# ------------------------------------------------------------------------------------------------ 3_pages.js
T["3_pages.js"] = [
(r'''["HORS TENSION", "AUTOTEST", "PR\u00caT, MOTEUR ARR\u00caT\u00c9", "D\u00c9MARRAGE", "MOTEUR EN MARCHE", "D\u00c9MARRAGE INTERROMPU", "ARR\u00caT DU MOTEUR", "VENTILATION MANUELLE"]''',
 r'''["NOT POWERED", "BUILT-IN TEST", "READY, ENGINE OFF", "ENGINE START", "ENGINE RUNNING", "START ABORTED", "ENGINE SHUTDOWN", "MANUAL DRY MOTORING"]'''),
(r'''["aucune", "pas d'allumage en 13 s", "Ng n'augmentait plus", "ITT au-dessus de 945 \u00b0C", "arr\u00eat demand\u00e9 par le pilote", "d\u00e9marreur au-del\u00e0 de 80 s"]''',
 r'''["none", "no light-up within 13 s", "Ng not increasing", "ITT above 945 \u00b0C", "aborted by the pilot", "starter over 80 s"]'''),
# accueil
(r'''			legende("tParc", "Groupe de parc", 62, "g");
			legende("tCoffre", "Coffre avant", 124, "g", 127, px(-66), py(212));
			legende("tPilote", "Porte pilote", 186, "g", 120, px(-66), py(318));
			legende("tCabine", "Porte de cabine", 400, "g", 161, px(-70), py(554));
			legende("tTrain", "Train", 470, "g");
			legende("tCapots", "Capots moteur", 62, "d", 152, px(56), py(48));
			legende("tCales", "Cales de roue", 124, "d");
			legende("tFrein", "Frein de parc", 186, "d");
			legende("tIssue", "Issue de secours", 400, "d", 167, px(70), py(470));
			legende("tVolets", "Volets", 470, "d");
''', r'''			legende("tParc", "Ground power unit", 62, "g");
			legende("tCoffre", "FWD baggage", 124, "g", 139, px(-66), py(212));
			legende("tPilote", "Pilot door", 186, "g", 103, px(-66), py(318));
			legende("tCabine", "Cabin door", 400, "g", 114, px(-70), py(554));
			legende("tTrain", "Landing gear", 470, "g");
			legende("tCapots", "Engine cowls", 62, "d", 135, px(56), py(48));
			legende("tCales", "Wheel chocks", 124, "d");
			legende("tFrein", "Parking brake", 186, "d");
			legende("tIssue", "Emergency exit", 400, "d", 159, px(70), py(470));
			legende("tVolets", "Flaps", 470, "d");
'''),
(r'''tuile(0, "Carburant")''', r'''tuile(0, "Fuel")'''),
(r'''tuile(1, "Autonomie")''', r'''tuile(1, "Endurance")'''),
(r'''tuile(2, "Masse")''', r'''tuile(2, "Weight")'''),
(r'''tuile(3, "Huile")''', r'''tuile(3, "Oil")'''),
(r'''"Alarmes en cours"''', r'''"Active alerts"'''),
(r'''new Texte(a, "t28 gras c", 0, 236, 442, 40, "Aucune alarme")''', r'''new Texte(a, "t28 gras c", 0, 236, 442, 40, "No alerts")'''),
(r'''"Raccourcis"''', r'''"Shortcuts"'''),
(r'''				return { g: g, b: new Bouton(b, 14 + (i % 2) * 210, 54 + Math.floor(i / 2) * 76, 202, 68, "accueil-" + cle, "", () => T.commander(cle)) };
''', r'''				return { g: g, b: new Bouton(b, 12 + (i % 2) * 211, 54 + Math.floor(i / 2) * 76, 205, 68, "accueil-" + cle, "", () => T.commander(cle), "", "t26") };
'''),
(r'''			new Bouton(b, 14, 54 + 2 * 76, 202, 68, "accueil-moteur", "Moteur", () => T.ouvrir(2));
			new Bouton(b, 224, 54 + 2 * 76, 202, 68, "accueil-perfs", "D\u00e9collage", () => T.ouvrir(7));
''', r'''			new Bouton(b, 12, 54 + 2 * 76, 205, 68, "accueil-moteur", "Engine", () => T.ouvrir(2), "", "t26");
			new Bouton(b, 223, 54 + 2 * 76, 205, 68, "accueil-perfs", "Takeoff", () => T.ouvrir(7), "", "t26");
'''),
(r'''vol ? "EN VOL" : V.vsol > 0.5 ? "AU SOL, ROULAGE" : "AU SOL, \u00c0 L'ARR\u00caT"''', r'''vol ? "IN FLIGHT" : V.vsol > 0.5 ? "ON GROUND, TAXIING" : "ON GROUND, STOPPED"'''),
(r'''(e === 3 ? "D\u00c9MARRAGE" : "MOTEUR EN MARCHE") : "MOTEUR ARR\u00caT\u00c9"''', r'''(e === 3 ? "ENGINE START" : "ENGINE RUNNING") : "ENGINE OFF"'''),
(r'''Math.round(100 * x) + " %", x > 0.005 ? "ambre" : "blanc"); };''', r'''Math.round(100 * x) + "%", x > 0.005 ? "ambre" : "blanc"); };'''),
(r'''? "OUVERTS" : g > 0.01 ? "GAUCHE OUVERT" : d > 0.01 ? "DROIT OUVERT" : "FERM\u00c9S"''', r'''? "OPEN" : g > 0.01 ? "LEFT OPEN" : d > 0.01 ? "RIGHT OPEN" : "CLOSED"'''),
(r'''this.tCales.mettre(cales ? "POS\u00c9ES" : "RETIR\u00c9ES",''', r'''this.tCales.mettre(cales ? "IN PLACE" : "REMOVED",'''),
(r'''V.freinParc > 0.5 ? "SERR\u00c9" : "DESSERR\u00c9"''', r'''V.freinParc > 0.5 ? "SET" : "RELEASED"'''),
(r'''sous ? "SOUS TENSION" : ca > 0.995 ? "BRANCH\u00c9" : ap > 0.005 ? (V.gpuDemande > 0.5 ? "ARRIVE" : "REPART") : "ABSENT"''', r'''sous ? "POWER ON" : ca > 0.995 ? "CONNECTED" : ap > 0.005 ? (V.gpuDemande > 0.5 ? "ARRIVING" : "LEAVING") : "NOT CONNECTED"'''),
(r'''sorti ? "SORTI" : rentre ? "RENTR\u00c9" : "EN MOUVEMENT"''', r'''sorti ? "DOWN" : rentre ? "UP" : "IN TRANSIT"'''),
(r'''this.tCarburant[1].mettre("\u00e9cart " + volume(Math.abs(V.gauche - V.droite)));''', r'''this.tCarburant[1].mettre("L/R diff. " + volume(Math.abs(V.gauche - V.droite)));'''),
(r'''this.tAutonomie[1].mettre(a >= 0 ? volume(V.debit) + "/h" : "moteur arr\u00eat\u00e9");''', r'''this.tAutonomie[1].mettre(a >= 0 ? milliers(nVolume(V.debit)) + (litres() ? " L/h" : " GPH") : "engine off");'''),
(r'''this.tMasse[1].mettre("maxi " + masse(maxi));''', r'''this.tMasse[1].mettre("max " + masse(maxi));'''),
(r'''V.uHuile <= 1.05 ? "BON" : "- " + huile(V.uHuile)''', r'''V.uHuile <= 1.05 ? "OK" : "-" + huile(V.uHuile)'''),
(r'''V.uHuile <= 1.05 ? "niveau normal" : "\u00e0 compl\u00e9ter"''', r'''V.uHuile <= 1.05 ? "level normal" : "add oil"'''),
(r'''l.t.mettre("ET " + (L.length - 5) + " AUTRES");''', r'''l.t.mettre("AND " + (L.length - 5) + " MORE");'''),
(r'''(al ? al + (al > 1 ? " alarmes" : " alarme") : "") + (al && me ? " et " : "") + (me ? me + (me > 1 ? " messages" : " message") : "")''', r'''(al ? al + (al > 1 ? " alerts" : " alert") : "") + (al && me ? " and " : "") + (me ? me + (me > 1 ? " messages" : " message") : "")'''),
(r'''this.alarmesVide.mettre(L.length ? "" : "Aucune alarme", "vert");''', r'''this.alarmesVide.mettre(L.length ? "" : "No alerts", "vert");'''),
(r'''			const court = { "Porte de cabine": "cabine", "Porte pilote": "pilote" };
			this.boutons.forEach(q => { const oui = this.T.ouvert(q.g), refus = q.g.refus(V, !oui); q.b.mettre((oui ? q.g.fermer : q.g.ouvrir) + " " + (court[q.g.nom] || (q.g === AU_SOL.cales ? "cales" : "GPU")), refus ? "gris" : ""); });
''', r'''			const court = g => g === AU_SOL.cales ? "chocks" : g === AU_SOL.parc ? "GPU" : g.nom.toLowerCase();
			this.boutons.forEach(q => { const oui = this.T.ouvert(q.g), refus = q.g.refus(V, !oui); q.b.mettre((oui ? q.g.fermer : q.g.ouvrir) + " " + court(q.g), refus ? "gris" : ""); });
'''),
# moteur
(r'''"Couple", "%", JAUGES.couple''', r'''"Torque", "%", JAUGES.couple'''),
(r'''"H\u00e9lice", "tr/min", JAUGES.helice''', r'''"Np", "RPM", JAUGES.helice'''),
(r'''"Huile", "psi", JAUGES.huileP''', r'''"Oil pressure", "psi", JAUGES.huileP'''),
(r'''"Huile", "\u00b0C", JAUGES.huileT''', r'''"Oil temperature", "\u00b0C", JAUGES.huileT'''),
(r'''"D\u00e9bit", "", JAUGES.debit''', r'''"Fuel flow", "", JAUGES.debit'''),
(r'''[["protTrq", "Couple"], ["protNg", "Ng"], ["protNp", "R\u00e9gime"], ["protPas", "Pas"]]''', r'''[["protTrq", "Torque"], ["protNg", "Ng"], ["protNp", "Np"], ["protPas", "Reverse"]]'''),
(r'''["D\u00e9marreur", "Allumage", "Sortie du drapeau", "Ralenti"]''', r'''["Starter", "Light-up", "Unfeathering", "Idle"]'''),
(r'''i ? "rep\u00e8re " + REPERES_DEMARRAGE[i] + " s" : "d\u00e9part"''', r'''i ? "typical " + REPERES_DEMARRAGE[i] + " s" : "start"'''),
(r'''ligne(0, "Essais de suite")''', r'''ligne(0, "Consecutive start attempts")'''),
(r'''ligne(1, "Prochain d\u00e9marrage")''', r'''ligne(1, "Next start")'''),
(r'''ligne(2, "Derni\u00e8re interruption")''', r'''ligne(2, "Last abort")'''),
(r'''ligne(3, "Ventilation du moteur")''', r'''ligne(3, "Dry motoring")'''),
(r'''carte(r, 764, 376, 456, 488, "D\u00e9passements")''', r'''carte(r, 764, 376, 456, 488, "Exceedances")'''),
(r'''150, 50, 170, 30, "maximum")''', r'''150, 50, 170, 30, "peak")'''),
(r'''324, 50, 110, 30, "dur\u00e9e")''', r'''324, 50, 110, 30, "duration")'''),
(r'''[["Couple", "depTrq", v => dec(v, 0) + " %"], ["Ng", "depNg", v => dec(v, 1) + " %"], ["ITT", "depItt", v => milliers(v) + " \u00b0C"], ["H\u00e9lice", "depNp", v => milliers(v) + " tr"], ["Vitesse", "depVmo", v => dec(v, 0) + " kt"]]''',
 r'''[["Torque", "depTrq", v => dec(v, 0) + "%"], ["Ng", "depNg", v => dec(v, 1) + "%"], ["ITT", "depItt", v => milliers(v) + " \u00b0C"], ["Np", "depNp", v => milliers(v) + " RPM"], ["Airspeed", "depVmo", v => dec(v, 0) + " KIAS"]]'''),
(r'''"Voir l'entretien"''', r'''"Go to Service page"'''),
(r'''this.debitUnite.mettre(uniteVolume() + "/h");''', r'''this.debitUnite.mettre(litres() ? "L/h" : "GPH");'''),
(r'''V.voie > 1.5 ? "Voie B aux commandes" : "Voie A aux commandes"''', r'''V.voie > 1.5 ? "Channel B in control" : "Channel A in control"'''),
(r'''enMarche ? "moteur en marche" : V.attente > 0.5 ? "attendre " + chrono(V.attente) : e === 0 ? "hors tension" : "possible"''', r'''enMarche ? "engine running" : V.attente > 0.5 ? "wait " + chrono(V.attente) : e === 0 ? "not powered" : "allowed"'''),
(r'''V.ventil > 0.5 ? "encore " + Math.ceil(V.ventil) + " s" : "arr\u00eat\u00e9e"''', r'''V.ventil > 0.5 ? Math.ceil(V.ventil) + " s left" : "off"'''),
(r'''nb ? nb + (nb > 1 ? " enregistr\u00e9s" : " enregistr\u00e9") : "aucun"''', r'''nb ? nb + " recorded" : "none"'''),
# masse
(r'''carte(r, 0, 0, 560, 250, "Carburant")''', r'''carte(r, 0, 0, 560, 250, "Fuel")'''),
(r'''[["Gauche", 20], ["Droite", 384]]''', r'''[["Left", 20], ["Right", 384]]'''),
(r'''["Autonomie", "D\u00e9bit"][i]''', r'''["Endurance", "Fuel flow"][i]'''),
(r'''carte(r, 0, 266, 560, 598, "Chargement")''', r'''carte(r, 0, 266, 560, 598, "Payload")'''),
(r'''b(20, 508, 168, "vide", "Vide",''', r'''b(20, 508, 168, "vide", "Empty",'''),
(r'''b(372, 508, 168, "maxi", "Maxi",''', r'''b(372, 508, 168, "maxi", "Max",'''),
(r'''"Centrage, en % de la corde"''', r'''"C.G. envelope, % MAC"'''),
(r'''etiquette(t, "t26 leg g", x, y, 180, 50, nom); return new Texte(t, "t28 gras d", x + 120, y, 168, 50); };''', r'''etiquette(t, "t26 leg g", x, y, 180, 50, nom); return new Texte(t, "t28 gras d", x + 124, y, 168, 50); };'''),
(r'''[lig(0, "Avion vide"), lig(1, "Masse totale"), lig(2, "Charge"), lig(3, "Centrage"), lig(6, "Carburant"), lig(7, "Marge"), lig(4, "Sans carburant"), lig(5, "R\u00e9servoirs vides")]''',
 r'''[lig(0, "Empty weight"), lig(1, "Gross weight"), lig(2, "Payload"), lig(3, "C.G."), lig(6, "Fuel"), lig(7, "Margin"), lig(4, "Zero fuel weight"), lig(5, "Zero fuel C.G.")]'''),
(r'''this.T.dire(p.nom + " : " + masse(p.max) + " au plus.", "refus");''', r'''this.T.dire(p.nom + ": " + masse(p.max) + " max.", "refus");'''),
(r'''q.v.mettre(w > 0.5 ? masse(w) : "vide",''', r'''q.v.mettre(w > 0.5 ? masse(w) : "empty",'''),
(r'''this.choix < 6 ? "1 adulte" : masse(this.type())''', r'''this.choix < 6 ? "1 adult" : masse(this.type())'''),
(r'''this.ecart.mettre("\u00e9cart " + volume(ecartG),''', r'''this.ecart.mettre("L/R diff. " + volume(ecartG),'''),
(r'''this.bas[1].mettre(volume(V.debit) + "/h", "blanc");''', r'''this.bas[1].mettre(milliers(nVolume(V.debit)) + (litres() ? " L/h" : " GPH"), "blanc");'''),
(r'''L.length ? L[0] : "Dans les limites du manuel"''', r'''L.length ? L[0] : "Within manual limits"'''),
(r'''q[3].mettre(dec(C.cg, 1) + " %", "blanc");''', r'''q[3].mettre(dec(C.cg, 1) + "%", "blanc");'''),
(r'''q[7].mettre(dec(C.cgSans, 1) + " %", "blanc");''', r'''q[7].mettre(dec(C.cgSans, 1) + "%", "blanc");'''),
# au sol
(r'''"Tout fermer"''', r'''"Close all"'''),
(r'''refus = g.nom + " : " + r.charAt(0).toLowerCase() + r.slice(1);''', r'''refus = g.nom + ": " + r.charAt(0).toLowerCase() + r.slice(1);'''),
(r'''n ? "Fermeture demand\u00e9e." : "Tout est d\u00e9j\u00e0 ferm\u00e9."''', r'''n ? "Closing requested." : "Everything is already closed."'''),
(r'''r || "Avion au sol, moteur arr\u00eat\u00e9 : tout est permis."''', r'''r || "On the ground, engine off: all controls available."'''),
(r'''"EN MOUVEMENT  " + Math.round(100 * x) + " %"''', r'''"MOVING  " + Math.round(100 * x) + "%"'''),
(r'''mot = "SOUS TENSION"; c = "cyan";''', r'''mot = "POWER ON"; c = "cyan";'''),
(r'''mot = !oui ? "D\u00c9PART DU CHARIOT" : ap < 1 ? "LE CHARIOT ARRIVE" : "BRANCHEMENT";''', r'''mot = !oui ? "GPU LEAVING" : ap < 1 ? "GPU ARRIVING" : "CONNECTING";'''),
(r'''aide = V.sol < 0.5 ? "Impossible en vol" : V.vsol > 0.5 ? "Avion en mouvement" : V.feu > 0.5 ? "Moteur en marche" : demarreur(V) ? "Le d\u00e9marreur tourne" : V.np > 10 ? "L'h\u00e9lice tourne encore" : q.cle === "capotG" ? "Bouchon d'huile \u00e0 remettre" : "Groupe du simulateur branch\u00e9";''',
 r'''aide = V.sol < 0.5 ? "Not available in flight" : V.vsol > 0.5 ? "Airplane moving" : V.feu > 0.5 ? "Engine running" : demarreur(V) ? "Starter engaged" : V.np > 10 ? "Propeller still turning" : q.cle === "capotG" ? "Refit the oil cap first" : "Simulator GPU connected";'''),
# entretien
(r'''"Usure des pi\u00e8ces"''', r'''"Component wear"'''),
(r'''new Bouton(c, 616, y + 4, 128, 58, "entretien-" + p.n''', r'''new Bouton(c, 616, y + 4, 128, 60, "entretien-" + p.n'''),
(r'''"Heures et cycles"''', r'''"Hours and cycles"'''),
(r'''["Heures de vol", "Heures moteur", "D\u00e9marrages", "Atterrissages", "dont durs"]''', r'''["Flight hours", "Engine hours", "Engine starts", "Landings", "Hard landings"]'''),
(r'''"\u00c0 pr\u00e9voir"''', r'''"Next due"'''),
(r'''carte(r, 776, 444, 444, 166, "Usure")''', r'''carte(r, 776, 444, 444, 166, "Wear")'''),
(r'''"\u00d7 " + x''', r'''"\u00d7" + x'''),
(r'''"Effacer les d\u00e9passements", 12, "Effacer les d\u00e9passements ?", "Les valeurs enregistr\u00e9es seront perdues.\n\u00c0 faire apr\u00e8s la visite du moteur."''',
 r'''"Clear exceedances", 12, "Clear exceedances?", "Recorded values will be lost.\nDo this after the engine inspection."'''),
(r'''"Remettre l'avion \u00e0 neuf", 13, "Remettre l'avion \u00e0 neuf ?", "Toutes les pi\u00e8ces reviennent \u00e0 neuf.\nLes heures et les cycles sont gard\u00e9s."''',
 r'''"Restore airplane to new", 13, "Restore airplane to new?", "All components return to new condition.\nHours and cycles are kept."'''),
(r'''"Tout remettre \u00e0 z\u00e9ro", 99, "Tout remettre \u00e0 z\u00e9ro ?", "Pi\u00e8ces, heures, cycles et d\u00e9passements repartent de z\u00e9ro."''',
 r'''"Reset everything", 99, "Reset everything?", "Components, hours, cycles and exceedances\nall restart from zero."'''),
(r'''q.v.mettre(p.d ? p.d(V) : Math.round(u) + " %", couleurUsure(u));''', r'''q.v.mettre(p.d ? p.d(V) : Math.round(u) + "%", couleurUsure(u));'''),
(r'''d: p.d ? p.d(V) : Math.round(u) + " %" });''', r'''d: p.d ? p.d(V) : Math.round(u) + "%" });'''),
(r'''nb ? nb + (nb > 1 ? " travaux" : " travail") : "rien d'urgent"''', r'''nb ? nb + (nb > 1 ? " items" : " item") : "nothing urgent"'''),
(r'''actif ? "ACTIVE" : "ARR\u00caT\u00c9E"''', r'''actif ? "ON" : "OFF"'''),
# vibrations
(r'''"Niveau dans le poste"''', r'''"Cockpit vibration level"'''),
(r'''"D'o\u00f9 viennent-elles ?"''', r'''"Sources"'''),
(r'''[["H\u00e9lice", "vibHelice"], ["Pales", "vibPales"], ["R\u00e9sonance", "vibReson"], ["D\u00e9crochage", "vibDecro"], ["Roulage", "vibSol"]]''', r'''[["Propeller", "vibHelice"], ["Blades", "vibPales"], ["Resonance", "vibReson"], ["Stall buffet", "vibDecro"], ["Ground roll", "vibSol"]]'''),
(r'''"Efforts aux commandes"''', r'''"Control forces"'''),
(r'''[["Profondeur", "effProf", 60, "pousser", "tirer"], ["Gauchissement", "effGauch", 40, "gauche", "droite"], ["Direction", "effDir", 150, "gauche", "droite"]]''', r'''[["Elevator", "effProf", 60, "push", "pull"], ["Aileron", "effGauch", 40, "left", "right"], ["Rudder", "effDir", 150, "left", "right"]]'''),
(r'''"60 derni\u00e8res secondes"''', r'''"Last 60 seconds"'''),
(r'''["- 60 s", "- 45 s", "- 30 s", "- 15 s", "maintenant"]''', r'''["-60 s", "-45 s", "-30 s", "-15 s", "now"]'''),
(r'''carte(r, 0, 662, 1220, 202, "R\u00e9gime de l'h\u00e9lice")''', r'''carte(r, 0, 662, 1220, 202, "Propeller RPM")'''),
(r'''col(0, "R\u00e9gime actuel")''', r'''col(0, "Current RPM")'''),
(r'''col(1, "Fr\u00e9quence principale")''', r'''col(1, "Main frequency")'''),
(r'''col(2, "R\u00e9sonance rencontr\u00e9e")''', r'''col(2, "Resonance range")'''),
(r'''col(3, "R\u00e9gime conseill\u00e9")''', r'''col(3, "Recommended RPM")'''),
(r'''v >= 60 ? "FORTES" : v >= 30 ? "SENSIBLES" : v >= 1 ? "NORMALES" : "AUCUNE"''', r'''v >= 60 ? "HIGH" : v >= 30 ? "NOTICEABLE" : v >= 1 ? "NORMAL" : "NONE"'''),
(r'''+ uniteMasse() : "aucun", w ? "blanc" : "gris"''', r'''+ uniteMasse() : "none", w ? "blanc" : "gris"'''),
(r'''tourne ? milliers(5 * Math.round(tr / 5)) + " tr/min" : "arr\u00eat\u00e9e"''', r'''tourne ? milliers(5 * Math.round(tr / 5)) + " RPM" : "stopped"'''),
(r'''P ? milliers(P.a) + " \u00e0 " + milliers(P.b) : "aucune"''', r'''P ? milliers(P.a) + " to " + milliers(P.b) : "none"'''),
(r'''vol ? "1 905 \u00e0 1 955" : P ? (dedans && tr < (P.a + P.b) / 2 ? "moins de " + milliers(P.a) : "plus de " + milliers(P.b)) : "libre"''', r'''vol ? "1,905 to 1,955" : P ? (dedans && tr < (P.a + P.b) / 2 ? "below " + milliers(P.a) : "above " + milliers(P.b)) : "any"'''),
(r'''dedans ? "Le montage du moteur r\u00e9sonne \u00e0 ce r\u00e9gime : ne vous y attardez pas." : vol ? "En vol, le FADEC garde l'h\u00e9lice \u00e0 1 925 tr/min." : P ? "Traversez la plage de r\u00e9sonance sans vous y arr\u00eater." : tourne ? "Aucune r\u00e9sonance rencontr\u00e9e depuis l'allumage de la tablette." : "H\u00e9lice arr\u00eat\u00e9e."''',
 r'''dedans ? "The engine mount resonates at this RPM: do not dwell here." : vol ? "In flight, the FADEC holds the propeller at 1,925 RPM." : P ? "Pass through the resonance range without pausing." : tourne ? "No resonance found since the tablet was turned on." : "Propeller stopped."'''),
# performances
(r'''new Bouton(c, 862, 8, 342, 56, "perfs-moment", "Valeurs du moment",''', r'''new Bouton(c, 862, 6, 342, 60, "perfs-moment", "Use current values",'''),
(r'''reglage(0, "Masse", "masse",''', r'''reglage(0, "Weight", "masse",'''),
(r'''reglage(1, "Altitude-pression", "altitude",''', r'''reglage(1, "Pressure altitude", "altitude",'''),
(r'''reglage(2, "Temp\u00e9rature", "temperature",''', r'''reglage(2, "Temperature", "temperature",'''),
(r'''reglage(3, "Vent dans l'axe", "vent",''', r'''reglage(3, "Wind component", "vent",'''),
(r'''"R\u00e9glez les valeurs plus haut."''', r'''"Adjust the values above."'''),
(r'''bloc(0, "D\u00e9collage", ["Rotation", "\u00c0 15 m", "Roulage", "Passage 15 m", "Couple au l\u00e2cher"])''', r'''bloc(0, "Takeoff", ["Rotation (VR)", "At 50 ft", "Ground roll", "Over 50 ft", "Torque at brake release"])'''),
(r'''bloc(1, "Mont\u00e9e", ["Vitesse", "Taux", "Pour 1 000 ft", "Couple"])''', r'''bloc(1, "Climb", ["Airspeed", "Rate of climb", "Time per 1,000 ft", "Torque"])'''),
(r'''bloc(2, "Atterrissage", ["Approche", "Toucher", "Roulage", "Passage 15 m", "D\u00e9crochage"])''', r'''bloc(2, "Landing", ["Approach", "Touchdown", "Ground roll", "Over 50 ft", "Stall, flaps LDG"])'''),
(r'''dit = x => x === null ? ["du moment", "leg"] : ["choisie", "cyan"];''', r'''dit = x => x === null ? ["current", "leg"] : ["set manually", "cyan"];'''),
(r'''(c.temp === null ? "du moment" : "choisie") + ", ISA " + (e < 0 ? "- " : "+ ") + Math.abs(e)''', r'''dit(c.temp)[0] + ", ISA " + (e < 0 ? "-" : "+") + Math.abs(e)'''),
(r'''C.vent > 0 ? "de face" : C.vent < 0 ? "arri\u00e8re" : "nul"''', r'''C.vent > 0 ? "headwind" : C.vent < 0 ? "tailwind" : "none"'''),
(r'''this.bPiste.mettre("Piste : " + PISTES''', r'''this.bPiste.mettre("Runway: " + PISTES'''),
(r'''this.bSep.mettre("S\u00e9parateur d'inertie : " + (C.separateur ? "marche" : "arr\u00eat"),''', r'''this.bSep.mettre("INERT SEP: " + (C.separateur ? "ON" : "OFF"),'''),
(r'''R => [R.vr + " kt", R.v50 + " kt", distance(R.roulage), distance(R.d50), Math.round(R.trq) + " %"]''', r'''R => [R.vr + " KIAS", R.v50 + " KIAS", distance(R.roulage), distance(R.d50), Math.round(R.trq) + "%"]'''),
(r'''R => ["124 kt", milliers(10 * Math.round(R.vz / 10)) + " ft/min", chrono(Math.round(60000 / R.vz)) + " min", "100 %"]''', r'''R => ["124 KIAS", milliers(10 * Math.round(R.vz / 10)) + " ft/min", chrono(Math.round(60000 / R.vz)) + " min", "100%"]'''),
(r'''R => [R.vapp + " kt", R.vtoucher + " kt", distance(R.roulage), distance(R.d50), R.vs + " kt"]''', r'''R => [R.vapp + " KIAS", R.vtoucher + " KIAS", distance(R.roulage), distance(R.d50), R.vs + " KIAS"]'''),
(r'''"Manuel du TBM 960, tableaux 5.9, 5.10.1 et 5.14, piste plate, freinage maximal sans inversion. Simulation seulement."''', r'''"TBM 960 manual, tables 5.9, 5.10.1 and 5.14. Level runway, maximum braking without reverse. Simulation use only."'''),
# reglages
(r'''carte(r, 0, 0, 1220, 238, "Luminosit\u00e9")''', r'''carte(r, 0, 0, 1220, 238, "Brightness")'''),
(r'''carte(r, 0, 254, 1220, 262, "Unit\u00e9s")''', r'''carte(r, 0, 254, 1220, 262, "Units")'''),
(r'''[["Masses et efforts", 1, "Livres (lb)", "Kilos (kg)"], ["Carburant", 2, "Gallons (gal)", "Litres (L)"], ["Distances", 4, "Pieds (ft)", "M\u00e8tres (m)"]]''', r'''[["Weights and forces", 1, "Pounds (lb)", "Kilograms (kg)"], ["Fuel", 2, "Gallons (gal)", "Liters (L)"], ["Distances", 4, "Feet (ft)", "Meters (m)"]]'''),
(r'''carte(r, 0, 532, 602, 170, "Tablette")''', r'''carte(r, 0, 532, 602, 170, "Tablet")'''),
(r'''"reglages-ranger", "Ranger",''', r'''"reglages-ranger", "Stow",'''),
(r'''"\u00c9teindre l'\u00e9cran"''', r'''"Turn screen off"'''),
(r'''"Liaison avec l'avion"''', r'''"Link to airplane"'''),
(r'''"Tablette Raystudio pour TBM 960"''', r'''"Raystudio tablet for TBM 960"'''),
(r'''"\u00c9teinte, un appui sur l'\u00e9cran la rallume. Rang\u00e9e, elle est dans son logement de la planche."''', r'''"When off, tap the screen to turn it back on. When stowed, it sits in its slot in the instrument panel."'''),
(r'''"Pour la simulation seulement."''', r'''"For simulation use only."'''),
(r'''this.lum.mettre(x + " %", "blanc");''', r'''this.lum.mettre(x + "%", "blanc");'''),
(r'''relie ? "SYST\u00c8MES RELI\u00c9S" : "PAS DE DONN\u00c9ES"''', r'''relie ? "SYSTEMS CONNECTED" : "NO DATA"'''),
(r'''relie ? "FADEC, usure et vibrations re\u00e7us" : "Les syst\u00e8mes de l'avion ne r\u00e9pondent pas"''', r'''relie ? "Receiving FADEC, wear and vibration data" : "Airplane systems are not responding"'''),
]

# ------------------------------------------------------------------------------------------------ 4_instrument.js
T["4_instrument.js"] = [
(r'''nom: "Accueil", titre: "\u00c9tat de l'avion"''', r'''nom: "Home", titre: "Airplane status"'''),
(r'''nom: "Moteur", titre: "Moteur et FADEC"''', r'''nom: "Engine", titre: "Engine and FADEC"'''),
(r'''nom: "Masse", titre: "Carburant et masse"''', r'''nom: "Weight", titre: "Fuel and weight"'''),
(r'''nom: "Au sol", titre: "Autour de l'avion, au sol"''', r'''nom: "Ground", titre: "Ground handling"'''),
(r'''nom: "Entretien", titre: "Usure et entretien"''', r'''nom: "Service", titre: "Wear and maintenance"'''),
(r'''nom: "Vibrations", titre: "Vibrations et efforts"''', r'''nom: "Vibration", titre: "Vibration and control forces"'''),
(r'''nom: "Perfs", titre: "Performances du manuel"''', r'''nom: "Performance", titre: "Performance tables"'''),
(r'''nom: "R\u00e9glages", titre: "R\u00e9glages"''', r'''nom: "Settings", titre: "Settings"'''),
(r'''new Bouton(h, 866, 8, 352, 56, "alarmes",''', r'''new Bouton(h, 866, 5, 352, 60, "alarmes",'''),
(r'''new Bouton(h, 1234, 8, 214, 56, "ranger", "Ranger",''', r'''new Bouton(h, 1234, 5, 214, 60, "ranger", "Stow",'''),
(r'''"question-annuler", "Annuler",''', r'''"question-annuler", "Cancel",'''),
(r'''"question-confirmer", "Confirmer",''', r'''"question-confirmer", "Confirm",'''),
(r'''"Moteur en marche : coupez-le d'abord." : demarreur(V) ? "Le d\u00e9marreur tourne : attendez son arr\u00eat." : ""''', r'''"Engine running: shut it down first." : demarreur(V) ? "Starter engaged: wait for it to stop." : ""'''),
(r'''"Un travail est d\u00e9j\u00e0 en cours."''', r'''"A job is already in progress."'''),
(r'''"Travail demand\u00e9..."''', r'''"Work requested..."'''),
(r'''"Refus\u00e9 : avion en vol ou en mouvement."''', r'''"Refused: airplane in flight or moving."'''),
(r'''"Refus\u00e9 : moteur en marche."''', r'''"Refused: engine running."'''),
(r'''"Travail " + x + " termin\u00e9."''', r'''"Job " + x + " done."'''),
(r'''"Les syst\u00e8mes de l'avion ne r\u00e9pondent pas : travail annul\u00e9."''', r'''"Airplane systems not responding: job canceled."'''),
(r'''texte.length > 44 ? texte.replace(" : ", " :\n") : texte''', r'''texte.length > 44 ? texte.replace(": ", ":\n") : texte'''),
(r'''console.error("TBM960_Tablette : " + m + "\n" + (e.stack || ""));''', r'''console.error("TBM960_Tablette: " + m + "\n" + (e.stack || ""));'''),
(r'''nb ? (nb > 1 ? nb + " alarmes" : L[0].t) : this.relie ? "Aucune alarme" : "Syst\u00e8mes sans donn\u00e9es"''', r'''nb ? (nb > 1 ? nb + " alerts" : L[0].t) : this.relie ? "No alerts" : "No system data"'''),
(r'''deux(Math.floor(s / 60) % 24) + ":" + deux(s % 60) + " Z"''', r'''deux(Math.floor(s / 60) % 24) + ":" + deux(s % 60) + "Z"'''),
]

# bouton : taille du texte au choix (les libelles anglais de l'accueil sont plus longs)
T["1_base.js"] += [
(r'''		constructor(parent, x, y, l, h, nom, texte, action, classe) {
''', r'''		constructor(parent, x, y, l, h, nom, texte, action, classe, taille) {
'''),
(r'''new Texte(e, "c gras " + (h >= 60 ? "t28" : "t26"), 0, 0, l - 4, h - 4, texte); }''', r'''new Texte(e, "c gras " + (taille || (h >= 60 ? "t28" : "t26")), 0, 0, l - 4, h - 4, texte); }'''),
]

fautes, faits = [], {}
for f, liste in T.items():
    t = (AVANT / f).read_text(encoding="utf-8")
    for i, (a, b) in enumerate(liste):
        n = t.count(a)
        if n != 1:
            fautes.append("%s, remplacement %d : %d fois au lieu d'une : %s" % (f, i + 1, n, a.strip()[:110]))
        else:
            t = t.replace(a, b)
    faits[f] = t
if fautes:
    print("\n".join(fautes)); sys.exit("rien n'est ecrit")
modifies = [f for f, t in faits.items() if (SOURCE / f).read_text(encoding="utf-8") not in (t, (AVANT / f).read_text(encoding="utf-8"))]
if modifies:
    sys.exit("modifies depuis la traduction, rien n'est ecrit : " + ", ".join(modifies))
if "--essai" not in sys.argv:
    for f, t in faits.items():
        n = SOURCE / (f + ".neuf")
        n.write_text(t, encoding="utf-8", newline="\n")
        os.replace(n, SOURCE / f)
print({f: len(l) for f, l in T.items()}, "remplacements", "verifies" if "--essai" in sys.argv else "ecrits")
