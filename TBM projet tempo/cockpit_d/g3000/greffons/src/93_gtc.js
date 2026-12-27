/* 93_gtc.js : greffon des deux controleurs tactiles. Nos pages s'inscrivent a cote de celles du jeu, dans la pile de l'ecran central */
class Tbm960Gtc extends gtc.AbstractG3000GtcPlugin {
	onInstalled() { G.style(G.ADRESSE); G.styleDepart(); this.depart = new G.Depart(this.binder.bus, "gtc"); G.styleGtc(); G.habillage(); this.liste = false; this.lec = null; this.vues = new Set(); this.temps = 0; this.E = {}; }
	onChecklistInit(def) { this.liste = !!def; }
	/* ce que nos pages demandent au jeu ; pane : volet que la page commande */
	service(s, pane) {
		const moi = this, bus = this.binder.bus, V = common.DisplayPanesUserSettings.getDisplayPaneManager(bus, pane), choisi = V.getSetting("displayPaneDesignatedView"), montre = V.getSetting("displayPaneView"), meteo = V.getSetting("displayPaneDesignatedWeatherView"), M = common.MapUserSettings.getDisplayPaneManager(bus, pane).getSetting("mapInsetMode"), va = c => { s.changePageTo(c); };
		const sv = {
			get liste() { return moi.liste; }, va: va, lit: G.L, ecrit: G.ecrireL, voletEst: L => L.indexOf(choisi.value) >= 0,
			volet: (vue, page) => { const m = vue === "weather-map", L = m ? ["weather-map", "weather-radar"] : [vue]; if (sv.voletEst(L)) { if (page) { va(page); } return; } const c = m ? meteo.value || vue : vue; choisi.value = c; montre.value = c; },
			encart: c => { if (c !== undefined) { M.value = c; } return M.value; },
			lumiere: (k, a) => { const q = G.ECRANS.find(x => x[0] === k), n = q[1], r = G.L(n), v = G.lire("L:1:WTG3000_" + q[2], "number") * 100; if (a === "auto") { G.ecrireL(n, r > 0 ? 0 : G.borner(Math.round(v / 10) * 10, 5, 100)); } else if (a) { G.ecrireL(n, G.borner(Math.round((r > 0 ? r : v) / 10) * 10 + a, 5, 100)); } return { v: r > 0 ? r : v, auto: !(r > 0) }; },
			etat: () => moi.etatEcrans(),
			get radar() { return this.rad || (this.rad = G.serviceRadar(common, bus, pane, gtc.GtcDialogs ? t => gtc.GtcDialogs.openMessageDialog(s, t) : null)); }
		};
		return sv;
	}
	/* page Display Status : dernier message de chaque ecran, battement de l'instrument de secours, appareils sans courant */
	etatEcrans() {
		const v = G.L("SEC_VIE"); if (v !== this.secV) { if (this.secV !== undefined) { const n = G.L("SEC_VERSION"), k = parseInt(String(G.VERSION).slice(-4), 16); this.E.sec = { t: this.temps, version: n === k ? G.VERSION : "#" + n.toString(16), base: "\u2013", ips: null, nb: G.L("SEC_DEFAUTS"), err: [] }; } this.secV = v; }
		return { t: this.temps, version: G.VERSION, E: this.E, cle: this.commandes ? this.commandes.dernier() : "", at: [G.L("AT_RECUES"), G.L("AT_REFUS")], coupes: ["PFD_1", "MFD", "PFD_2", "TOUCH_CTRL_1", "TOUCH_CTRL_2", "STBY_INSTR", "ADC_1", "ADC_2", "AHRS_1", "AHRS_2", "GPS_1", "GPS_2", "GPS_NAV_1", "GPS_NAV_2", "COM_1", "COM_2", "XPDR_1", "XPDR_2", "AUDIO", "AOA", "RADIO_ALTI", "WXR", "TAS", "AP_CTRL", "AP_SERVOS", "ENGINE_AIRFRAME_1", "ENGINE_AIRFRAME_2", "FUEL_GAGE_1", "FUEL_GAGE_2"].filter(n => G.lire("CIRCUIT ON:" + G.num("circuit", "Circuit_" + n), "bool") < 0.5).map(n => n.replace(/_/g, " ")) };
	}
	registerGtcViews(s) {
		G.sur("etat", () => { const b = this.binder.bus; b.getSubscriber().on("tbm960_etat").handle(d => { this.E[d.ecran] = Object.assign({}, d, { t: this.temps }); }); G.statut(b, common, "gtc" + (s.instrumentIndex || 1)); this.commandes = new G.Commandes(b); })();
		G.sur("radar", () => { G.ecouteRadar(common, this.binder.bus, s); })();
		const F = sdk.FSComponent, moi = this, P = gtc.GtcViewLifecyclePolicy, dest = new G.Destination(sdk, this.binder.fms, this.binder.facLoader);
		class Vue extends gtc.GtcView {
			constructor(p) { super(p); this.r = F.createRef(); this.page = null; }
			onAfterRender() { G.sur("page tactile", () => { this.page = new this.props.dessin(this.r.instance, moi.service(s, this.props.displayPaneIndex)); this._title.set(this.page.titre); })(); }
			onResume() { moi.vues.add(this); if (this.page) { this.page.reprise(); } }
			onPause() { moi.vues.delete(this); }
			onGtcInteractionEvent(e) { return !!G.sur("touche tactile", () => this.page && this.page.evenement && this.page.evenement(e), false)(); }
			render() { return F.buildComponent("div", { ref: this.r, class: "tbm960-hote", style: "position:absolute;left:0px;top:0px;width:990px;height:768px" }); }
			destroy() { moi.vues.delete(this); super.destroy(); }
		}
		const K = common.GtcViewKeys, pages = [[K.WeatherRadarSettings, G.PageRadar, P.Transient], [K.MfdHome, G.PageAccueil, P.Static], [K.AircraftSystems, G.PageSystemes, P.Persistent], ["Tbm960PlanInfo", G.PagePlanInfo, P.Transient], ["Tbm960Pressu", G.PagePressu, P.Transient], ["Tbm960Brassage", G.PageBrassage, P.Transient], ["Tbm960Entretien", G.PageEntretien, P.Transient], ["Tbm960Eclairage", G.PageEclairage, P.Transient], ["Tbm960Etat", G.PageEtat, P.Transient]];
		pages.forEach(q => s.registerView(q[2], q[0], "MFD", (service, mode, pane) => F.buildComponent(Vue, { gtcService: service, controlMode: mode, displayPaneIndex: pane, dessin: q[1] })));
		const c = new G.Cadence(0.1), lent = new G.Cadence(1);
		G.boucle(this.binder.bus, "controleur tactile", dt => { this.temps += dt; if (!this.vues.size || !c.maj(dt)) { return; } if (!this.lec) { this.lec = new G.Lecture("GTC"); } if (lent.maj(0.1)) { this.lec.fms = dest.maj(); } const m = this.lec.maj(0.1); this.vues.forEach(v => { if (v.page) { v.page.maj(m); } }); });
	}
}
sdk.registerPlugin(G.protege(Tbm960Gtc, ["onInstalled", "onChecklistInit", "registerGtcViews"]));
