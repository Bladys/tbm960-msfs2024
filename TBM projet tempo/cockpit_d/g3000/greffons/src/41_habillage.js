/* 41_habillage.js : couleurs du vrai GTC du TBM 960 posees sur les pages du jeu.
   La page de base prend ses couleurs dans des variables de style : on ne change que ces variables et les deux bandes de droite.
   Teintes relevees sur la photo du GTC allume, blanc ramene a 255 [E : photo, donc a quelques niveaux pres]. */
G.habillage = function () {
	if (document.getElementById("tbm960-habillage")) { return; }
	const s = document.createElement("style"); s.id = "tbm960-habillage";
	s.textContent = "html:root{--touch-button-background:linear-gradient(#3b7c8c 0%,#17414c 6%,#061317 13%,#000 20%,#000 100%);--touch-button-border:2px solid #cfe5e3}"
		+ "html:root .gtc-main{--gtc-black-background-gradient:linear-gradient(#16303a 0px,#050c0f 28px,#000 48px);--gtc-black-background-border:2px solid #6f8f92}"
		+ ".gtc-horizontal .button-bar{--touch-button-border:2px solid #2f5358;background:linear-gradient(#6d999c,#3f7076)}"
		+ ".gtc-horizontal .label-bar{background:#5fd3cd}";
	document.head.appendChild(s);
};
