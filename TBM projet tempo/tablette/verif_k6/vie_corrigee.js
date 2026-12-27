const path=require('path'),ES=path.join(__dirname,'..','ecran_k6','essai');
const {monter}=require(path.join(ES,'faux_page.js')),CAS=require(path.join(ES,'cas_moteur.js'));
(async()=>{
 const E=await monter({fichier:path.join(__dirname,'page_corrigee.js'),page:3,id:0});
 CAS.poser(E.AVION,'ralenti'); await E.avancer(3000);
 const vif=E.T.pages[2].p.sous[0].p; const n=()=>vif.images;
 const sv=require('vm').runInContext('SimVar',E.bac), vrai=sv.GetSimVarValue; let lus={}; sv.GetSimVarValue=(a,u)=>{lus[a]=(lus[a]||0)+1;return vrai.call(sv,a,u)};
 const live=['ELECTRICAL BATTERY ESTIMATED CAPACITY PCT:1','TURB ENG IS IGNITING:1','ELECTRICAL BATTERY LOAD:1'];
 const mesure=async(nom)=>{await E.avancer(1500);const a=n();lus={};await E.avancer(3000);console.log(nom.padEnd(28),'images en 3 s:',n()-a,' lectures Live:',live.map(k=>lus[k]||0).join('/'));};
 await mesure('Live visible');
 E.T.pages[2].p.choisir(1); await mesure('onglet Gauges');
 E.T.pages[2].p.choisir(0); await mesure('retour Live');
 E.T.ouvrir(6); await mesure('autre page (Service)');
 E.T.ouvrir(3); await mesure('retour Engine');
 E.AVION.l('TAB_ALLUMEE',0); await mesure('tablette eteinte');
 E.AVION.l('TAB_ALLUMEE',1); E.AVION.l('TAB_VISIBLE',0); E.AVION.l('TAB_POS',0); await mesure('tablette rangee');
 E.AVION.l('TAB_VISIBLE',1); await mesure('ressortie');
 E.T.confirmer('a','b',()=>{}); await mesure('question par-dessus'); E.T.repondre(false);
 // noeuds DOM
 const compte=()=>{let c=0;(function f(e){c++;(e.children||e.childNodes||[]).forEach?.(f)})(E.T.racine);return c};
 const c0=compte(); await E.avancer(5000); console.log('noeuds DOM avant/apres 5 s:',c0,compte());
 console.log('erreurs:',JSON.stringify(Object.keys(E.T.defauts)),JSON.stringify(Object.keys(E.T.lecteur.defauts)));
 // batterie telle que la doc v2+ la decrit
 const lit=()=>E.textes().filter(t=>/CHARG|NO DATA|SWITCHED|NO CURRENT|FULL|GPU|GENERATOR ON| V$| A$|^\d+%$|^-$/.test(t)).slice(0,9).join(' | ');
 const bat=(o)=>E.AVION.poserSim(o);
 const cas=async(nom,o)=>{bat(o);await E.avancer(11000);console.log(nom.padEnd(52),lit());};
 E.AVION.pas=()=>{};
 const z={'ELECTRICAL GENERATOR ACTIVE:1':0,'GENERAL ENG COMBUSTION:1':0,'EXTERNAL POWER ON:1':0};
 await cas('BATT OFF, froid (v2+: volts 0, load 0)',Object.assign({},z,{'ELECTRICAL MASTER BATTERY:1':0,'ELECTRICAL BATTERY ESTIMATED CAPACITY PCT:1':0.92,'ELECTRICAL BATTERY LEVEL:1':92,'ELECTRICAL BATTERY VOLTAGE:1':0,'ELECTRICAL BATTERY LOAD:1':0,'ELECTRICAL BUS VOLTAGE:1':0}));
 await cas('Batterie A PLAT, BATT ON (tout 0)',{'ELECTRICAL MASTER BATTERY:1':1,'ELECTRICAL BATTERY ESTIMATED CAPACITY PCT:1':0,'ELECTRICAL BATTERY LEVEL:1':0});
 await cas('charge non servie (0/0), batterie fournit 24.5 V',{'ELECTRICAL BATTERY VOLTAGE:1':24.5,'ELECTRICAL BUS VOLTAGE:1':24.5,'ELECTRICAL BATTERY LOAD:1':12});
 process.exit(0);
})();
