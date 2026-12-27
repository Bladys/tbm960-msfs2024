
	/* ============================== 9 ter. Terrains, METAR, vent et calcul par piste ============================== */

	/* Noms d'appels, unites et codes releves le 24/12/2026 dans le code public de Microsoft (msfs-avionics-mirror, src/sdk/navigation) et dans la
	 * documentation SimConnect ; aucun code n'en est repris. Le jeu donne des metres, des degres, des caps vrais, la position du milieu de la piste
	 * et une longueur qui comprend les seuils decales. Ici tout est rendu en pieds. Origine des valeurs : [O] manuel, [E] estimation.
	 *
	 * Terrains.charger(icao, fini)       fini({ erreur, terrain })
	 * Terrains.proche(lat, lon, fini)    fini({ erreur, terrain, distance })   terrain dont une piste est la plus proche ; distance a cette piste, milles nautiques
	 * Terrains.metar(icao, fini)         fini({ erreur, metar })               metar : objet de lireMetar
	 * Terrains.preparer()                facultatif, peu apres l'allumage : le branchement prend 2 s, autant les gagner sur le premier appel
	 *   erreur : "" ou un texte a afficher, et alors terrain ou metar vaut null. fini est appele une seule fois, toujours apres le retour de l'appel. Chaque appel a 8 s pour etre branche, puis
	 *   8 s pour repondre, et la recherche au loin 8 s de plus : 8 s au plus quand le jeu est muet.
	 *
	 * terrain : { icao, nom, lat, lon, altitude (ft), fermees: ["13L"] (sens de piste fermes, absents de la liste), pistes: [
	 *   { nom ("09", "27L"), capVrai, capMagnetique (null si la declinaison manque), longueur (ft, toute la piste : roulage au decollage),
	 *     longueurAtterrissage (ft, apres le seuil decale), largeur (ft), surface (nom anglais), piste (indice dans PISTES, piste seche ; null : rien au manuel),
	 *     altitude (ft, au seuil), pente (%, + si elle monte dans ce sens ; null si inconnue), seuilDecale (ft), lat, lon (debut de la piste dans ce sens) } ] }
	 *
	 * pisteDuMoment(terrain, lat, lon, capVrai, enVol), lireMetar(texte), ventPiste(de, vent, capVrai, variable), altitudePression(altitude, qnh), calculPiste({...}) :
	 * decrits plus bas, chacun au-dessus de sa fonction. Rien d'autre ne sort de ce morceau. */
	const PistesOutils = (function () {
		const MARGE_MINI = 0.15;          /* [E] sous 15 % de marge, "juste" : usage des calculateurs (Navigraph), pas une valeur du manuel */
		const VENT_FACE_MAXI = 40;        /* kt de face comptes au plus : fin du graphique 5.7.1 [O] */
		const TRAVERS_DEMONTRE = 20;      /* kt [O 4.5.26 et 5.7.1] ; valeur demontree, que le manuel ne presente pas comme une limite [O 1.4.2] : une reserve, pas un refus */
		const VENT_ARRIERE_TRACE = 20;    /* kt d'arriere : fin du graphique 5.7.1 [O] ; au-dela, le calcul continue avec la meme regle et le dit */
		const FROID_DECOLLAGE = -40;      /* deg C [O 2.6.1] : temperature minimale au demarrage et au decollage */
		const ATTENTE = 130;              /* [E] m entre l'axe et un avion au point d'attente : 90 a 107,5 m a l'Annexe 14, un peu plus sur les terrains hauts */
		const FINALE = 15000;             /* [E] m : au-dela, un avion dans l'axe n'est plus "devant" la piste */

		/* surface dans le simulateur : [nom, indice dans PISTES si elle est seche]. null : le manuel ne donne aucun chiffre, ou l'avion n'a rien a y faire.
		 * Herbe sans precision : comptee "courte" (+10 %), entre les deux autres [E]. Neige : null, le roulage peut tripler [O 4.5.10]. Glace : "glissante" (+30 %) */
		const SURFACES = {
			0: ["Concrete", 0], 1: ["Grass", 2], 2: ["Water", null], 3: ["Bumpy grass", null], 4: ["Asphalt", 0], 5: ["Short grass", 2], 6: ["Long grass", 4], 7: ["Hard turf", 1],
			8: ["Snow", null], 9: ["Ice", 5], 10: ["Urban", null], 11: ["Forest", null], 12: ["Dirt", null], 13: ["Coral", null], 14: ["Gravel", null], 15: ["Oil-treated", null],
			16: ["Steel mats", null], 17: ["Bituminous", 0], 18: ["Brick", 0], 19: ["Macadam", 0], 20: ["Planks", null], 21: ["Sand", null], 22: ["Shale", null], 23: ["Tarmac", 0],
			24: ["Track", null], 26: ["Water", null], 27: ["Water", null], 28: ["Water", null], 29: ["Water", null], 30: ["Water", null], 31: ["Water", null], 32: ["Painted", 0]
		};
		const HERBES = [1, 2, 4];         /* indices de PISTES */

		const RADIAN = Math.PI / 180, METRES_PAR_DEGRE = 6371008.8 * RADIAN, POUCE_MERCURE = 33.863886;      /* hPa par pouce de mercure */
		const nombre = x => typeof x === "number" && isFinite(x), dixieme = x => Math.round(x * 10) / 10;

		/* ---- petites distances : la Terre est prise plate autour de la piste ---- */
		function pointVers(lat, lon, cap, m) {
			return { lat: lat + m * Math.cos(cap * RADIAN) / METRES_PAR_DEGRE, lon: lon + m * Math.sin(cap * RADIAN) / (METRES_PAR_DEGRE * Math.cos(lat * RADIAN)) };
		}
		/* position vue du debut d'une piste, en metres : le long de l'axe, puis a droite de l'axe */
		function surAxe(p, lat, lon) {
			const e = (((lon - p.lon + 540) % 360 + 360) % 360 - 180) * METRES_PAR_DEGRE * Math.cos((lat + p.lat) / 2 * RADIAN), n = (lat - p.lat) * METRES_PAR_DEGRE;
			const s = Math.sin(p.capVrai * RADIAN), c = Math.cos(p.capVrai * RADIAN);
			return { long: e * s + n * c, droite: e * c - n * s };
		}
		/* distance en metres jusqu'au trait de la piste */
		function distancePiste(p, lat, lon) {
			const a = surAxe(p, lat, lon), l = p.longueur * METRE, d = a.long < 0 ? -a.long : a.long > l ? a.long - l : 0;
			return Math.sqrt(d * d + a.droite * a.droite);
		}

		/* ============ terrains, lus dans le jeu ============ */
		const Terrains = (function () {
			const DELAI = 8000;             /* ms sans reponse du jeu : au-dela, l'appel rend une erreur */
			const BRANCHEMENT = 2000;       /* ms entre le branchement et la premiere demande, comme le code public */
			const GARDE = 30000;            /* ms pendant lesquelles un terrain en retard est encore attendu : l'erreur est deja rendue, mais il servira a la demande suivante */
			const LECTURE_PROCHE = 3000;    /* ms laissees a chacun des terrains voisins */
			const DEMANDE_PISTES = 64;      /* donnees voulues : les pistes, sans les procedures ni les parkings */
			const CLASSES = 2 + 4 + 32;     /* terrains a piste dure, a piste souple, prives ; ni hydrobases ni helisurfaces */
			const PRES = 10000, LOIN = 50 * 1852, VOISINS = 12;      /* rayons de recherche en metres, nombre de terrains */
			const LETTRES = ["", "L", "R", "C", "W", "A", "B"], POINTS = { 37: "N", 38: "NE", 39: "E", 40: "SE", 41: "S", 42: "SW", 43: "W", 44: "NW" };
			/* seuls ces textes arrivent a l'ecran ; toute autre erreur devient ILLISIBLE, et son detail va dans la console */
			const SANS_JEU = "Simulator airport data not available", MUET = "No answer from the simulator", ILLISIBLE = "Simulator data not readable", INCONNU = "Airport not found";

			const memoire = {};             /* terrains deja lus : une piste ne change pas pendant un vol */
			let pret = null, attentes = [];
			let session = null, numero = null, presents = {}, enCours = {}, arrivees = {};

			/* ---- appels ---- */
			const pont = () => typeof Coherent !== "undefined" && !!Coherent && typeof Coherent.call === "function";
			/* toujours une promesse, meme si l'appel leve une exception */
			function appeler() {
				const a = arguments;
				return new Promise(oui => { oui(Coherent.call.apply(Coherent, a)); });
			}
			/* une reponse et une seule ; tardif : menage a faire quand le jeu n'a pas repondu a temps ; compter : le delai repart de zero */
			function reponse(fini, cle, tardif) {
				let clos = false, minuterie = 0;
				const rendre = r => {
					if (clos) { return; }
					clos = true;
					clearTimeout(minuterie);
					setTimeout(() => fini(r), 0);
				};
				const refuser = texte => { const r = { erreur: texte }; r[cle] = null; rendre(r); };
				const echouer = e => {
					if (clos) { return; }
					if (e === SANS_JEU || e === MUET || e === INCONNU) { refuser(e); return; }
					console.error("TBM960_Tablette, airports: " + e);
					refuser(ILLISIBLE);
				};
				const compter = () => { if (clos) { return; } clearTimeout(minuterie); minuterie = setTimeout(() => { if (tardif) { tardif(); } refuser(MUET); }, DELAI); };
				compter();
				return { rendre: rendre, refuser: refuser, echouer: echouer, compter: compter };
			}
			/* une seule fois par page. Si le jeu ne rappelle jamais, l'essai est oublie et l'appel suivant recommence */
			function brancher() {
				if (pret) { return pret; }
				if (typeof RegisterViewListener !== "function" || !pont()) { return Promise.reject(SANS_JEU); }
				let relie = false;
				const essai = new Promise((oui, non) => {
					let ecouteur = null, rappele = false;
					const abonner = () => {
						if (relie || !rappele || !ecouteur) { return; }
						relie = true;
						ecouteur.on("SendAirport", terrainRecu);
						ecouteur.on("NearestSearchCompletedWithStruct", rechercheFinie);
						setTimeout(oui, BRANCHEMENT);
					};
					try {
						ecouteur = RegisterViewListener("JS_LISTENER_FACILITY", () => { rappele = true; abonner(); }, true);
						abonner();
					} catch (e) {
						relie = false;
						console.error("TBM960_Tablette, airports: " + e);
						non(SANS_JEU);
					}
				});
				const oublier = () => { if (!relie && pret === essai) { pret = null; } };
				pret = essai;
				essai.then(null, oublier);
				setTimeout(oublier, DELAI);
				return essai;
			}

			/* ---- un terrain ---- */
			/* structure du jeu, ou ancien code de 12 caracteres dont le nom commence au huitieme */
			const identDe = x => String(!x ? "" : typeof x === "string" ? x.substr(7) : x.ident).trim();

			function terrainRecu(f) {
				if (!f) { return; }
				/* un autre instrument a pu demander le meme terrain sans ses pistes : on attend le bon envoi */
				if (nombre(f.loadedDataFlags) && (f.loadedDataFlags & DEMANDE_PISTES) === 0) { return; }
				const ident = identDe(f.icaoStruct || f.icao);
				attentes = attentes.filter(a => {
					if (a.ident !== ident) { return true; }
					a.oui(f);
					return false;
				});
			}
			/* demande un terrain ; le jeu dit d'abord s'il existe, puis l'envoie par evenement */
			function demander(icao, delai) {
				return new Promise((oui, non) => {
					const a = { ident: identDe(icao), oui: oui }, laisser = raison => { attentes = attentes.filter(x => x !== a); non(raison); };
					attentes.push(a);
					setTimeout(() => laisser(MUET), delai);
					appeler("LOAD_AIRPORT_FROM_STRUCT", icao, DEMANDE_PISTES).then(existe => { if (existe === false) { laisser(INCONNU); } }, laisser);
				}).then(f => {
					const t = convertir(f);
					if (t.pistes.length) { memoire[t.icao] = t; }
					return t;
				});
			}
			function lire(ident) {
				if (memoire[ident]) { return Promise.resolve(memoire[ident]); }
				return demander({ __Type: "JS_ICAO", type: "A", region: "", airport: "", ident: ident }, GARDE).catch(e => {
					if (e !== INCONNU) { throw e; }
					/* refuse tel quel : la recherche par nom rend la structure exacte, s'il y en a une */
					return appeler("SEARCH_BY_IDENT_WITH_STRUCT", ident, 1, 10).then(l => {
						const s = (l || []).filter(x => x && x.type === "A" && identDe(x) === ident)[0];
						if (!s) { throw INCONNU; }
						return demander(s, GARDE);
					});
				});
			}

			/* ---- du jeu vers la tablette ---- */
			const pied = m => Math.round(m / METRE);
			const cap360 = c => { const x = Math.round(((c % 360) + 360) % 360 * 100) / 100; return x === 0 ? 360 : x; };

			/* "9" et le code 1 donnent "09L" */
			function nomPiste(texte, code) {
				const t = String(texte).trim().toUpperCase(), m = /^(\d{1,2})([LRCWAB]?)$/.exec(t), n = m ? Number(m[1]) : 0;
				return (n >= 1 && n <= 36 ? deux(n) : POINTS[n] || t || "?") + (LETTRES[code] || (m ? m[2] : ""));
			}
			/* un nom qui commence par "TT:" est une cle a traduire par le jeu */
			function nomTerrain(x, secours) {
				let s = typeof x === "string" ? x : "";
				if (s.indexOf("TT:") === 0) {
					try { s = typeof Utils !== "undefined" && Utils && Utils.Translate ? Utils.Translate(s) : ""; } catch (e) { s = ""; }
					if (typeof s !== "string" || s.indexOf("TT:") === 0) { s = ""; }
				}
				return s.trim() || secours;
			}
			function convertir(f) {
				const ident = identDe(f.icaoStruct || f.icao), sol = nombre(f.altitude) ? f.altitude : null, decl = nombre(f.magvar) ? f.magvar : null;
				const T = { icao: ident, nom: nomTerrain(f.name, ident), lat: f.lat, lon: f.lon, altitude: sol === null ? null : pied(sol), pistes: [], fermees: [] };
				(f.runways || []).forEach(q => {
					if (!(q.length > 0) || !nombre(q.direction) || !nombre(q.latitude) || !nombre(q.longitude)) { return; }
					const milieu = nombre(q.elevation) ? q.elevation : sol, surface = SURFACES[q.surface] || ["Unknown", null];
					/* un seuil a zero juste alors que la piste est ailleurs : donnee absente. On prend l'altitude du milieu, et la pente est inconnue.
					 * Pente entre les deux seuils, longueur prise sans les seuils decales : meme convention que le code public */
					const seuils = [q.primaryElevation, q.secondaryElevation], connus = seuils.every(x => nombre(x) && !(x === 0 && Math.abs(milieu) > 5));
					const decales = [q.primaryThresholdLength, q.secondaryThresholdLength].map(x => x > 0 ? x : 0), entre = q.length - decales[0] - decales[1];
					String(q.designation || "?").split("-").slice(0, 2).forEach((texte, i) => {
						const nom = nomPiste(texte, i ? q.designatorCharSecondary : q.designatorCharPrimary), cap = q.direction + 180 * i;
						if ((i ? q.secondaryClosed : q.primaryClosed) === true) { T.fermees.push(nom); return; }
						const debut = pointVers(q.latitude, q.longitude, cap + 180, q.length / 2), alt = connus ? seuils[i] : milieu;
						T.pistes.push({
							nom: nom, capVrai: cap360(cap), capMagnetique: decl === null ? null : cap360(cap - decl),      /* declinaison positive vers l'est */
							longueur: pied(q.length), longueurAtterrissage: pied(q.length - decales[i]), largeur: q.width > 0 ? pied(q.width) : 0,
							surface: surface[0], piste: surface[1], altitude: alt === null ? null : pied(alt),
							pente: connus && entre > 0 ? Math.round((seuils[1 - i] - seuils[i]) / entre * 10000) / 100 || 0 : null,      /* jamais -0 */
							seuilDecale: pied(decales[i]), lat: debut.lat, lon: debut.lon
						});
					});
				});
				/* par numero, puis L, C, R */
				const cle = p => p.nom.replace("C", "M");
				T.pistes.sort((a, b) => cle(a) < cle(b) ? -1 : cle(a) > cle(b) ? 1 : 0);
				return T;
			}

			/* ---- terrain le plus proche ---- */
			/* une seule session : le jeu la garde jusqu'a la fin du vol, et n'envoie que ce qui a change depuis la recherche precedente */
			function ouvrirSession() {
				if (!session) {
					const s = appeler("START_NEAREST_SEARCH_SESSION_WITH_STRUCT", 1).then(id => {
						numero = id;
						appeler("SET_NEAREST_AIRPORT_FILTER", id, 0, CLASSES).then(null, () => { });
						return id;
					});
					session = s;
					s.then(null, () => { if (session === s) { session = null; } });
				}
				return session;
			}
			function oublierSession() { session = null; numero = null; presents = {}; enCours = {}; arrivees = {}; }

			function rechercheFinie(r) {
				if (!r || r.sessionId !== numero) { return; }
				(r.removed || []).forEach(x => { delete presents[identDe(x)]; });
				(r.added || []).forEach(x => { presents[identDe(x)] = x; });
				const liste = Object.keys(presents).map(k => presents[k]), suite = enCours[r.searchId];
				/* l'evenement peut devancer la reponse qui donne le numero de la recherche */
				if (suite) { delete enCours[r.searchId]; suite(liste); } else { arrivees[r.searchId] = liste; }
			}
			function chercher(lat, lon, rayon) {
				return ouvrirSession().then(id => appeler("SEARCH_NEAREST", id, lat, lon, rayon, VOISINS)).then(n => {
					if (arrivees[n]) { const l = arrivees[n]; delete arrivees[n]; return l; }
					return new Promise(oui => { enCours[n] = oui; });
				});
			}
			/* le point de reference d'un grand terrain peut etre plus loin que le petit terrain d'a cote : on compare les pistes elles-memes */
			function meilleur(liste, lat, lon) {
				const un = s => memoire[identDe(s)] ? Promise.resolve(memoire[identDe(s)]) : demander(s, LECTURE_PROCHE).catch(e => {
					if (e !== MUET && e !== INCONNU) { console.error("TBM960_Tablette, airport " + identDe(s) + ": " + e); }
					return null;
				});
				return Promise.all(liste.map(un)).then(l => {
					let r = null;
					l.forEach(t => {
						if (!t || !t.pistes.length) { return; }
						const d = Math.min.apply(null, t.pistes.map(p => distancePiste(p, lat, lon)));
						if (!r || d < r.d) { r = { t: t, d: d }; }
					});
					return r;
				});
			}

			/* ---- ce que la page appelle ---- */
			const code = x => String(x === null || x === undefined ? "" : x).trim().toUpperCase(), valable = c => /^[A-Z0-9]{2,8}$/.test(c), A_SAISIR = "Enter a valid airport code";

			function charger(icao, fini) {
				const ident = code(icao), r = reponse(fini, "terrain");
				if (!valable(ident)) { r.refuser(A_SAISIR); return; }
				(memoire[ident] ? Promise.resolve() : brancher().then(r.compter)).then(() => lire(ident)).then(t => {
					if (t.pistes.length) { r.rendre({ erreur: "", terrain: t }); } else { r.refuser(t.fermees.length ? "All runways closed at " + ident : "No runway at " + ident); }
				}).catch(e => { if (e === INCONNU) { r.refuser("Airport " + ident + " not found"); } else { r.echouer(e); } });
			}

			function proche(lat, lon, fini) {
				const r = reponse(fini, "terrain", oublierSession);
				if (!nombre(lat) || !nombre(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) { r.refuser("Airplane position not available"); return; }
				const essai = rayon => chercher(lat, lon, rayon).then(l => meilleur(l, lat, lon));
				brancher().then(r.compter).then(() => essai(PRES)).then(x => { if (x) { return x; } r.compter(); return essai(LOIN); }).then(x => {
					if (x) { r.rendre({ erreur: "", terrain: x.t, distance: dixieme(x.d / 1852) }); } else { r.refuser("No airport within 50 NM"); }
				}).catch(r.echouer);
			}

			function metar(icao, fini) {
				const ident = code(icao), r = reponse(fini, "metar");
				if (!valable(ident)) { r.refuser(A_SAISIR); return; }
				brancher().then(r.compter).then(() => appeler("GET_METAR_BY_IDENT", ident)).then(m => {
					const x = metarDuJeu(m);
					if (x) { r.rendre({ erreur: "", metar: x }); } else { r.refuser("No METAR for " + ident); }
				}).catch(r.echouer);
			}
			/* le jeu rend un objet : le texte d'abord, puis ses champs pour ce que le texte ne dit pas ; null s'il n'y a rien d'utile */
			function metarDuJeu(m) {
				if (!m || m.icao === "") { return null; }
				const x = lireMetar(typeof m === "string" ? m : m.metarString), vitesse = [1, 3600 / 1852, 1000 / 1852][m.windSpeedUnits];
				if (x.vent === null && m.windSpeed >= 0 && vitesse) {
					x.vent = dixieme(m.windSpeed * vitesse);
					x.variable = m.vrb === true;
					x.de = !x.variable && x.vent > 0 && m.windDir >= 0 ? m.windDir : null;
					x.rafales = m.gust > 0 ? dixieme(m.gust * vitesse) : null;
				}
				if (x.temperature === null && m.temp > -100) { x.temperature = m.temp; }
				if (x.rosee === null && m.dew > -100) { x.rosee = m.dew; }
				if (x.qnh === null) { x.qnh = m.altimeterQ > 850 ? m.altimeterQ : m.altimeterA > 25 ? dixieme(m.altimeterA * POUCE_MERCURE) : null; }
				if (!x.station && m.icao) { x.station = String(m.icao); }
				return x.vent === null && x.temperature === null && x.qnh === null ? null : x;
			}

			return { charger: charger, proche: proche, metar: metar, preparer: () => { brancher().then(null, () => { }); } };
		})();

		/* ============ METAR ============
		 * rend { station, heure ("1700Z"), de (deg vrai) ou null, vent (kt), rafales ou null, variable (VRB), secteur ([de, a], annonce mais non compte) ou null,
		 * temperature, rosee (deg C), qnh (hPa), visibilite (m ; 10000 pour "10 km ou plus"), texte }. null pour ce qui manque. Calme : vent 0 et de null.
		 * Ni la tendance ni les remarques ne comptent */
		function lireMetar(texte) {
			const brut = String(texte === null || texte === undefined ? "" : texte).replace(/\s+/g, " ").replace(/^ | ?=? ?$/g, "");
			const r = { station: "", heure: "", de: null, vent: null, rafales: null, variable: false, secteur: null, temperature: null, rosee: null, qnh: null, visibilite: null, texte: brut };
			const mots = brut.toUpperCase().split(/ (?:RMK|TEMPO|BECMG|NOSIG|INTER|PROB\d\d|FM\d{4,6})(?: |$)/)[0].split(" ");
			const degres = s => /^M?\d/.test(s || "") ? (s.charAt(0) === "M" ? -Number(s.slice(1)) || 0 : Number(s)) : null;
			const vitesse = (s, unite) => dixieme(Number(s.replace("P", "")) * (unite === "MPS" ? 3600 / 1852 : unite === "KMH" ? 1000 / 1852 : 1));
			let lu = false;      /* temperature deja lue, meme si elle manque ("//") */
			mots.forEach((m, i) => {
				let x;
				if ((x = /^\d\d(\d{4}Z)$/.exec(m))) {
					if (!r.heure) { r.heure = x[1]; r.station = /^[A-Z][A-Z0-9]{3}$/.test(mots[i - 1] || "") ? mots[i - 1] : ""; }
				} else if ((x = /^(\d{3}|VRB|\/\/\/)(P?\d{2,3})(?:G(P?\d{2,3}))?(KT|MPS|KMH)$/.exec(m))) {
					if (r.vent !== null) { return; }
					r.vent = vitesse(x[2], x[4]);
					r.variable = x[1] === "VRB";
					r.de = r.vent > 0 && /^\d/.test(x[1]) ? Number(x[1]) : null;
					r.rafales = x[3] ? vitesse(x[3], x[4]) : null;
				} else if ((x = /^(\d{3})V(\d{3})$/.exec(m))) {
					if (!r.secteur) { r.secteur = [Number(x[1]), Number(x[2])]; }
				} else if (m === "CAVOK") {
					if (r.visibilite === null) { r.visibilite = 10000; }
				} else if ((x = /^(\d{4})(?:NDV|NE|NW|SE|SW|[NSEW])?$/.exec(m))) {
					/* la premiere est la visibilite dominante ; celles qui suivent sont celles d'un secteur */
					if (r.visibilite === null) { r.visibilite = x[1] === "9999" ? 10000 : Number(x[1]); }
				} else if ((x = /^[MP]?(\d{1,2})(?:\/(\d{1,2}))?SM$/.exec(m))) {
					/* milles terrestres ; "1 1/2SM" est ecrit en deux mots */
					const entier = Number(x[2]) > 0 && /^\d$/.test(mots[i - 1] || "") ? Number(mots[i - 1]) : 0;
					if (r.visibilite === null) { r.visibilite = Math.round((entier + Number(x[1]) / (Number(x[2]) || 1)) * 1609.344); }
				} else if ((x = /^(M?\d{1,2}|\/\/|XX)\/(M?\d{1,2}|\/\/|XX)?$/.exec(m))) {
					if (!lu) { lu = true; r.temperature = degres(x[1]); r.rosee = degres(x[2]); }
				} else if ((x = /^Q(\d{4})$/.exec(m))) {
					if (r.qnh === null && x[1] > 850 && x[1] < 1100) { r.qnh = Number(x[1]); }
				} else if ((x = /^A(\d{4})$/.exec(m))) {
					if (r.qnh === null && x[1] > 2500 && x[1] < 3250) { r.qnh = dixieme(x[1] / 100 * POUCE_MERCURE); }
				}
			});
			return r;
		}

		/* ============ vent et altitude ============ */

		/* composantes sur une piste : { axe (+ de face), travers (valeur absolue), cote ("L", "R" ou "") }. Vent inconnu : axe et travers null.
		 * Vent variable, ou sans direction : le pire cas pour chacune, tout arriere pour les distances et tout de travers pour la limite */
		function ventPiste(de, vent, capVrai, variable) {
			if (!nombre(vent) || !nombre(capVrai)) { return { axe: null, travers: null, cote: "" }; }
			if (vent === 0) { return { axe: 0, travers: 0, cote: "" }; }
			if (variable || !nombre(de)) { return { axe: -vent, travers: vent, cote: "" }; }
			const a = (de - capVrai) * RADIAN, t = vent * Math.sin(a);
			return { axe: vent * Math.cos(a), travers: Math.abs(t), cote: Math.abs(t) < 0.5 ? "" : t > 0 ? "R" : "L" };
		}

		/* altitude en ft et QNH en hPa, atmosphere type : 288,15 K, 6,5 K par km, 1013,25 hPa. null s'il manque une valeur */
		function altitudePression(altitude, qnh) {
			if (!nombre(altitude) || !(qnh > 0)) { return null; }
			return altitude + 288.15 / 0.0065 / METRE * (1 - Math.pow(qnh / 1013.25, 287.05287 * 0.0065 / 9.80665));
		}

		/* ============ piste sur laquelle, ou devant laquelle, se trouve l'avion ============
		 * Dans l'ordre : sur la piste, dans le sens ou il regarde ; sur la piste mais en travers, le seuil le plus proche ; au point d'attente, nez vers la piste, le
		 * seuil le plus proche ; avant le seuil et dans l'axe (alignement ou finale). Sinon null.
		 * enVol, facultatif : true ne garde que l'axe (survoler une piste en travers n'est pas y etre), false ne garde l'axe qu'aux abords du seuil */
		function pisteDuMoment(terrain, lat, lon, capVrai, enVol) {
			if (!terrain || !terrain.pistes || !nombre(lat) || !nombre(lon) || !nombre(capVrai)) { return null; }
			let choix = null, note = Infinity;
			const retenir = (p, n) => { if (n < note) { note = n; choix = p; } };
			terrain.pistes.forEach(p => {
				const a = surAxe(p, lat, lon), l = p.longueur * METRE, demi = Math.max(15, p.largeur * METRE / 2 + 5), loin = Math.abs(a.droite), recul = -a.long;
				const tourne = (capVrai - p.capVrai) * RADIAN, face = Math.cos(tourne);
				if (enVol !== true && recul <= 100 && a.long <= l + 100) {
					if (loin <= demi) {
						if (face >= 0.5) { retenir(p, 1 - face); } else if (face > -0.5) { retenir(p, 10 + a.long / 1000); }
					/* le nez doit pointer vers l'axe, a 30 degres au moins de la parallele. Les deux sens d'une piste ont le meme ecart : le seuil le plus proche l'emporte */
					} else if (loin <= ATTENTE && Math.sin(tourne) * (a.droite > 0 ? -1 : 1) >= 0.5) { retenir(p, 100 + loin + a.long / 100); }
				}
				/* dans l'axe a 30 degres pres, avec une tolerance laterale de 5 % de la distance ; en vol, l'avion peut deja etre au-dessus de la piste */
				if (face >= 0.86 && recul <= (enVol === false ? 150 : FINALE) && (enVol === true ? a.long <= l : recul > 0) && loin <= demi + 0.05 * Math.max(0, recul)) { retenir(p, 1000 + loin); }
			});
			return choix;
		}

		/* ============ decollage ou atterrissage sur une piste ============
		 * C : { sens ("decollage" ou "atterrissage"), masse (lb), alt (altitude-pression, ft), temp (deg C), axe (kt, + de face), travers (kt), piste (indice dans PISTES),
		 *       separateur, longueur (ft, celle qui sert : piste.longueur au decollage, piste.longueurAtterrissage a l'atterrissage), pente (%) }
		 * rend { refus ("" ou la raison ; alors aucun chiffre), vr, v50, roulage, d50, couple, vz (decollage), vapp, vtoucher, vs (atterrissage), longueur,
		 *        margeRoulage, marge (longueur - d50), margePourcent (marge en % de d50), etat ("bon", "juste", "non" ; "" si la longueur de piste manque),
		 *        limites (ce qui empeche d'etre "bon"), graves (les premieres de ces limites, qui font "non" : piste trop courte, trop froid pour decoller ; les autres sont des reserves),
		 *        notes (ce qui n'est pas compte, ou compte au plus prudent), pente }. null pour ce qui manque.
		 * vz : montee initiale au decollage, remise des gaz a l'atterrissage, a la vitesse iasRemise. Tout vient de performances(), donc des tableaux 5.6.1, 5.9, 5.10.1, 5.10.10 et 5.14 */
		function calculPiste(C) {
			const decolle = C.sens !== "atterrissage", longueur = C.longueur > 0 ? C.longueur : null, pente = nombre(C.pente) ? C.pente : null;
			const r = {
				refus: "", vr: null, v50: null, roulage: null, d50: null, couple: null, vz: null, iasRemise: null, vapp: null, vtoucher: null, vs: null,
				longueur: longueur, margeRoulage: null, marge: null, margePourcent: null, etat: "non", limites: [], graves: 0, notes: [], pente: pente
			};
			const travers = nombre(C.travers) ? Math.abs(C.travers) : 0, graves = [], reserves = [], juger = () => { r.limites = graves.concat(reserves); r.graves = graves.length; };
			if (decolle && C.temp < FROID_DECOLLAGE) { graves.push("Below " + FROID_DECOLLAGE + " \u00b0C: takeoff not allowed"); }
			if (travers > TRAVERS_DEMONTRE + 0.05) { reserves.push("Crosswind " + travers.toFixed(travers < TRAVERS_DEMONTRE + 1 ? 1 : 0) + " kt, above the " + TRAVERS_DEMONTRE + " kt demonstrated"); }
			if (C.axe < -VENT_ARRIERE_TRACE - 0.05) { reserves.push("Tailwind above " + VENT_ARRIERE_TRACE + " kt: beyond the manual chart"); }
			juger();

			r.refus = !(C.masse > 0) ? "Weight missing" : !nombre(C.alt) ? "Pressure altitude missing" : !nombre(C.temp) ? "Temperature missing" : !nombre(C.axe) ? "Wind missing" :
				!PISTES[C.piste] ? "No figure in the manual for this surface" : "";
			if (r.refus) { return r; }

			const separateur = !!C.separateur, face = Math.min(C.axe, VENT_FACE_MAXI);
			const P = performances({ masse: C.masse, alt: C.alt, temp: C.temp, vent: face, piste: C.piste, separateur: separateur }), t = decolle ? P.decollage : P.atterrissage;
			if (t.refus) { r.refus = t.refus; return r; }
			r.roulage = t.roulage;
			r.d50 = t.d50;
			const montee = [];      /* remarques sur la montee : apres celles qui touchent la distance */
			if (decolle) {
				r.vr = t.vr;
				r.v50 = t.v50;
				r.couple = t.trq;
				if (!P.montee.refus) { r.vz = P.montee.vz; if (P.montee.garde.length) { montee.push("Climb: figures for " + P.montee.garde.join(", ")); } }
				else { montee.push(separateur ? "No climb rate in the manual with INERT SEP on" : "Climb rate: outside the manual table"); }
			} else {
				if (!P.remise.refus) { r.vz = P.remise.vz; r.iasRemise = P.remise.ias; if (P.remise.garde.length) { montee.push("Go-around: figures for " + P.remise.garde.join(", ")); } }
				else { montee.push(separateur ? "No go-around climb in the manual with INERT SEP on" : "Go-around climb: outside the manual table"); }
				r.vapp = t.vapp;
				r.vtoucher = t.vtoucher;
				r.vs = t.vs;
			}

			/* sous le bas des tableaux, performances() garde leur premiere ligne : c'est plus prudent, et c'est dit */
			const T = (decolle ? MANUEL.decollage : MANUEL.atterrissage)[0];
			if (C.masse < T.lb - 0.5) { r.notes.push("Below " + masse(T.lb) + ": figures for " + masse(T.lb)); }
			if (C.alt < T.alt[0] - 0.5) { r.notes.push("Below sea level: figures for sea level"); }
			if (P.ecartIsa < T.isa[0] - 0.05) { r.notes.push("Colder than ISA " + T.isa[0] + ": figures for ISA " + T.isa[0]); }
			if (C.axe > face) { r.notes.push("Headwind counted up to " + face + " kt only"); }
			if (pente !== null && Math.abs(pente) >= 0.05) { r.notes.push("Slope " + (pente > 0 ? "+" : "-") + Math.abs(pente).toFixed(1) + "% not counted: no figure in the manual"); }
			if (!separateur && HERBES.indexOf(C.piste) >= 0) { r.notes.push("Grass: the manual calls for INERT SEP on"); }      /* [O 4.5.27] */
			r.notes = r.notes.concat(montee);

			if (longueur === null) { r.etat = graves.length ? "non" : ""; return r; }
			r.margeRoulage = longueur - r.roulage;
			r.marge = longueur - r.d50;
			r.margePourcent = r.marge / r.d50 * 100;
			if (r.marge < 0) { graves.unshift("Runway too short by " + distance(-r.marge)); }
			else if (r.marge < MARGE_MINI * r.d50) { reserves.unshift("Margin " + Math.floor(r.margePourcent) + "%, below " + Math.round(MARGE_MINI * 100) + "%"); }
			juger();
			r.etat = graves.length ? "non" : reserves.length ? "juste" : "bon";
			return r;
		}

		return { Terrains: Terrains, pisteDuMoment: pisteDuMoment, lireMetar: lireMetar, ventPiste: ventPiste, altitudePression: altitudePression, calculPiste: calculPiste };
	})();
	const Terrains = PistesOutils.Terrains, pisteDuMoment = PistesOutils.pisteDuMoment, lireMetar = PistesOutils.lireMetar, ventPiste = PistesOutils.ventPiste,
		altitudePression = PistesOutils.altitudePression, calculPiste = PistesOutils.calculPiste;
