/* 46_liste.js : listes de controle de l'ecran central. Bouton CHECK des volants, et veille du gestionnaire des coches de la page du jeu.
   Manuel : le bouton du volant sert a valider les lignes, rien d'autre (« items acknowledgment function only »). Il ne decoche donc jamais : une ligne deja
   verte est passee. En bas de liste, il ouvre la liste suivante, comme la molette [E].
   Un appui publie le meme ordre que la molette de l'ecran tactile ; la page du jeu coche la ligne et passe elle-meme a la suivante. */
G.Listes = class {
	constructor(bus, common) {
		this.bus = bus; this.pub = bus.getPublisher(); this.n = 0; this.endormi = 0; this.sans = 0; this.reveils = 0; this.S = {}; this.dernier = 0; const I = common.DisplayPaneIndex, s = bus.getSubscriber(); this.V = [I.LeftMfd, I.RightMfd, I.LeftPfd, I.RightPfd];
		this.R = {}; this.V.forEach(v => { const r = common.DisplayPanesUserSettings.getDisplayPaneManager(bus, v); this.R[v] = [r.getSetting("displayPaneView"), r.getSetting("displayPaneVisible")]; const e = this.S[v] = { g: -1, l: -1, b: -1, i: -1 };
			s.on("checklist_pane_selected_group_index_" + v).handle(x => { e.g = x; }); s.on("checklist_pane_selected_list_index_" + v).handle(x => { e.l = x; }); s.on("checklist_pane_selected_item_index_" + v).handle(x => { e.i = x; });
			s.on("checklist_pane_selected_branch_stack_" + v).handle(x => { e.b = x && x.length ? x[x.length - 1].branchIndex : -1; }); });
		/* volet de la derniere manoeuvre : c'est lui que le volant suit si deux volets montrent une liste */
		s.on("display_pane_view_event").handle(G.sur("listes, volet", e => { if (e && /^display_pane_checklist_/.test(e.eventType)) { this.dernier = e.displayPaneIndex; } }));
		s.on("hEvent").handle(G.sur("bouton CHECK", h => { if (h === "TBM960_CHECK") { this.valide(); } }));
		G.boucle(bus, "listes", dt => this.veille(dt));
	}
	page() { const e = document.querySelector("wtg3000-mfd"); return e && e.fsInstrument || null; }
	volet() { const L = this.V.filter(v => this.R[v][0].value === "checklist" && this.R[v][1].value !== false); return L.indexOf(this.dernier) >= 0 ? this.dernier : L.length ? L[0] : -1; }
	/* ligne encadree : null au pied de la liste ou si l'etat n'est pas lisible */
	ligne(v) {
		const p = this.page(), e = this.S[v], st = p && p.checklistStateProvider && p.checklistStateProvider.state, l = st && e.i >= 0 && st.groups[e.g] && st.groups[e.g].lists[e.l]; if (!l) { return null; }
		return (e.b >= 0 && l.branches[e.b] ? l.branches[e.b].items : l.items)[e.i] || null;
	}
	valide() {
		const p = this.page(), a = p && p.avionicsStatus && p.avionicsStatus.get && p.avionicsStatus.get(); if (a && a.current !== 3) { return; }        /* ecran pas encore en marche : on ne coche rien a l'aveugle */
		const v = this.volet(); if (v < 0) { return; } this.reveille(); const q = this.ligne(v), fait = !!(q && q.isCompleted && q.isCompleted.get()); this.n++;
		this.pub.pub("display_pane_view_event", { displayPaneIndex: v, eventType: fait ? "display_pane_checklist_next" : "display_pane_checklist_push", eventData: undefined }, true, false);
	}
	/* La page du jeu reveille son gestionnaire tout a la fin de la mise sous tension. Si une etape d'avant echoue, il dort : la liste s'affiche, la ligne
	   s'encadre, et aucun appui ne coche, sans un mot. On le reveille alors nous-memes. Une demi-seconde d'attente laisse passer la mise sous tension normale. */
	veille(dt) { this.sans = this.dort() ? this.sans + dt : 0; if (this.sans > 0.5) { this.reveille(); } }
	dort() { const p = this.page(), m = p && p.checklistManager; return !!(m && m.isAwake === false && typeof m.wake === "function" && p.avionicsGlobalPowerState === true); }
	reveille() { if (this.dort()) { this.page().checklistManager.wake(); this.reveils++; this.sans = 0; G.erreur("listes", "gestionnaire des coches endormi sous tension, reveille"); } }
};
