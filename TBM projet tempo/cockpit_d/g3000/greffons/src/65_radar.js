/* 65_radar.js : radar meteo utilisable d'un seul geste. Le radar du jeu demarre eteint ; allume, il reste en veille, et chaque volet doit encore etre mis sur Weather a la main,
   sur une echelle de 20 NM : d'ou un ecran noir. Ici : la touche « WX Radar Controls » de l'ecran pilote ouvre le radar dans son volet et ses reglages sur l'ecran tactile du
   meme cote (le manuel place les commandes du radar sur les ecrans tactiles, p869) ; en vol, un radar allume ou un volet radar qui s'ouvre passe seul en Weather [E].
   Au sol, il reste en veille comme le vrai (coupe au sol, p59) : seul le pilote peut l'emettre, par la page tactile et son avertissement. */
G.RADAR = { VUE: "weather-radar", VEILLE: "Standby", METEO: "Weather", ECHELLE: 3 };           /* noms du code du jeu, garminsdk ; echelle proposee au premier allumage : 60 NM [E] */
G.modesRadar = function (common) { const M = (typeof garmin !== "undefined" && garmin && garmin.WeatherRadarOperatingMode) || common.WeatherRadarOperatingMode; if (M && M.Weather !== undefined) { G.RADAR.VEILLE = M.Standby; G.RADAR.METEO = M.Weather; } };
G.radarAuSol = () => G.lire("SIM ON GROUND", "bool") > 0.5;

/* ecran central : allumage et volets, pour les quatre volets que les ecrans tactiles commandent */
G.RadarVol = class {
	constructor(common, bus) {
		G.modesRadar(common); const R = common.WeatherRadarUserSettings, P = common.DisplayPanesUserSettings, I = common.DisplayPaneIndex, lit = (M, n) => { const s = M.getSetting(n); if (!s) { throw new Error("reglage absent : " + n); } return s; };
		this.actif = lit(R.getMasterManager(bus), "wxrActive"); this.vols = 0; this.avant = false; this.regle = false;
		this.V = [I.LeftPfd, I.LeftMfd, I.RightMfd, I.RightPfd].map(i => { const r = R.getDisplayPaneManager(bus, i), p = P.getDisplayPaneManager(bus, i); return { i, mode: lit(r, "wxrOperatingMode"), echelle: lit(r, "wxrRangeIndex"), vue: lit(p, "displayPaneView"), visible: lit(p, "displayPaneVisible"), vu: false }; });
	}
	maj(dt) {
		const on = !!this.actif.value, sol = G.radarAuSol(); this.vols = sol ? 0 : this.vols + dt; const allume = on && !this.avant, enVol = this.vols > 5; this.avant = on;
		if (allume && !this.regle) { this.regle = true; this.V.forEach(v => { if (v.echelle.value === 1) { v.echelle.value = G.RADAR.ECHELLE; } }); }
		const decolle = enVol && !this.volait; this.volait = enVol;
		this.V.forEach(v => {
			const vu = v.vue.value === G.RADAR.VUE && !!v.visible.value;
			/* seulement au moment ou quelque chose change : une veille choisie ensuite par le pilote est gardee */
			if (on && enVol && vu && v.mode.value === G.RADAR.VEILLE && (allume || decolle || !v.vu)) { v.mode.value = G.RADAR.METEO; }
			v.vu = vu && on;
		});
	}
};
/* ecran pilote : la touche ouvre le radar dans le volet, l'allume, et demande la page de reglages a l'ecran tactile du meme cote */
G.ouvreRadar = function (common, bus, n) {
	const i = n === 1 ? common.DisplayPaneIndex.LeftPfd : common.DisplayPaneIndex.RightPfd, P = common.DisplayPanesUserSettings.getDisplayPaneManager(bus, i), V = G.RADAR.VUE;
	P.getSetting("displayPaneDesignatedWeatherView").value = V; P.getSetting("displayPaneDesignatedView").value = V; P.getSetting("displayPaneView").value = V; P.getSetting("displayPaneVisible").value = true;
	common.WeatherRadarUserSettings.getMasterManager(bus).getSetting("wxrActive").value = true;
	bus.getPublisher().pub("tbm960_radar", { cote: n, volet: i }, true, false);
};
/* ecran tactile : demande le volet a l'ecran central, qui arbitre entre les deux tactiles, attend sa reponse, puis montre la page de reglages du radar.
   Repond celui qui tient deja ce volet, sinon celui du meme cote ; un seul ecran tactile en marche repond pour les deux cotes [E] */
G.ecouteRadar = function (common, bus, s) {
	const moi = s.displayPaneControlIndex || s.instrumentIndex || 1, courant = k => G.lire("CIRCUIT ON:" + G.num("circuit", "Circuit_TOUCH_CTRL_" + k), "bool") > 0.5, lit = o => o && o.get ? o.get() : -1, page = (common.GtcViewKeys && common.GtcViewKeys.WeatherRadarSettings) || "WeatherRadarSettings"; let demande = 0;
	bus.getSubscriber().on("tbm960_radar").handle(G.sur("page radar", d => {
		if (!d || !d.volet) { return; } const n = ++demande, autre = 3 - moi, tientMoi = lit(s.selectedDisplayPane) === d.volet, tientAutre = lit(s.otherGtcSelectedPane) === d.volet && courant(autre);
		if (tientAutre || (!tientMoi && d.cote !== moi && courant(d.cote))) { return; }
		if (lit(s.activeControlMode) !== "MFD") { s.changeControlModeTo("MFD"); }              /* appele deja en mode MFD, il ramenerait a l'accueil */
		if (!tientMoi) { bus.getPublisher().pub("gtc_" + moi + "_display_pane_select", d.volet, true, false); }
		let essais = 0; const attend = G.sur("page radar", () => {
			if (n !== demande) { return; } if (lit(s.selectedDisplayPane) !== d.volet) { if (++essais < 30) { setTimeout(attend, 100); } return; }      /* trois secondes, puis on laisse la page comme elle est */
			const v = lit(s.activeView); if (!v || v.key !== page) { s.changePageTo(page); }
		}); attend();
	}));
};
