// menu.mjs textes [page]           : tous les textes visibles du menu du jeu, avec leur place
// menu.mjs clique "Vol libre" [n]  : clique (evenements de la page, sans la souris de Windows) sur l'element qui porte ce texte exact (n : le n-ieme)
// menu.mjs xy 640 720              : clique au point donne (pixels de la page)
// menu.mjs ecrit "TFFR"            : ecrit dans le champ actif
import { execFileSync } from "node:child_process"; import path from "node:path"; import { fileURLToPath } from "node:url";
const ICI = path.dirname(fileURLToPath(import.meta.url)), OUTIL = path.join(ICI, "..", "..", "essai_2312", "page_js.mjs");
const [mode, a, b] = process.argv.slice(2);
const js = f => { try { const s = execFileSync(process.execPath, [OUTIL, "mainUi", f, "9000"], { encoding: "utf8", timeout: 15000, env: { ...process.env, MAXI: "900000" } }).trim(); let o = s; for (let i = 0; i < 2; i++) try { o = JSON.parse(o); } catch (e) { } return o; } catch (e) { return "echec : " + String(e.stdout || e.message).slice(0, 300); } };
const BASE = `var V=function(e){var b=e.getBoundingClientRect();return b.width>0&&b.height>0&&b.left<innerWidth&&b.top<innerHeight&&b.right>0&&b.bottom>0;};
var T=function(){var r=[],w=document.createTreeWalker(document.documentElement,NodeFilter.SHOW_TEXT,null,false),n;while(n=w.nextNode()){var t=(n.nodeValue||"").trim();if(t){var e=n.parentElement;if(e&&V(e))r.push([t,e]);}}return r;};
var C=function(x,y,e){e=e||document.elementFromPoint(x,y);if(!e)return "rien";var o={bubbles:true,cancelable:true,view:window,clientX:x,clientY:y,screenX:x,screenY:y,button:0,buttons:1};
["mousemove","mouseover","mouseenter","mousedown","mouseup","click"].forEach(function(k){try{e.dispatchEvent(new MouseEvent(k,o));}catch(q){}});return e.tagName+"#"+e.id+"."+e.className;};`;
if (mode === "textes") { const r = js(`(function(){${BASE}return JSON.stringify(T().map(function(p){var b=p[1].getBoundingClientRect();return [p[0].slice(0,70),Math.round(b.left),Math.round(b.top),Math.round(b.width),Math.round(b.height)];}));})()`); if (Array.isArray(r)) for (const l of r) console.log(l.slice(1).join(",").padEnd(20), l[0]); else console.log(r); }
else if (mode === "clique") console.log(js(`(function(){${BASE}var L=T().filter(function(p){return p[0]===${JSON.stringify(a)};});if(!L.length)return "texte absent";var e=L[${Number(b || 1) - 1}][1],b=e.getBoundingClientRect(),x=b.left+b.width/2,y=b.top+b.height/2,s=document.elementFromPoint(x,y);return JSON.stringify([L.length,Math.round(x),Math.round(y),C(x,y,s||e)]);})()`));
else if (mode === "xy") console.log(js(`(function(){${BASE}return JSON.stringify(C(${Number(a)},${Number(b)}));})()`));
else if (mode === "ecrit") console.log(js(`(function(){var e=document.activeElement;if(!e||!("value" in e)){e=[].slice.call(document.querySelectorAll("input")).filter(function(i){var b=i.getBoundingClientRect();return b.width>0&&b.top<innerHeight;})[0];}if(!e)return "aucun champ";e.focus();e.value=${JSON.stringify(a)};["input","change","keyup"].forEach(function(k){e.dispatchEvent(new Event(k,{bubbles:true}));});return e.tagName+" "+e.id+" = "+e.value;})()`));
else console.log(js(a));
