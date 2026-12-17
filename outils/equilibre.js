// Équilibre des castes : toutes les paires de decks (36 x 36, deux sièges), R répétitions, IA contre IA.
// Usage, depuis le dépôt : node outils/equilibre.js [R=6] [remplacements.js]   (SEED=n pour changer la graine, PAIRES=1 pour le détail des paires)
const fs=require('fs');
const html=fs.readFileSync(require('path').join(__dirname,'..','jeu','index.html'),'utf8'); const R=+process.argv[2]||6;
let js=html.slice(html.lastIndexOf('<script>')+8,html.lastIndexOf('</script>'));
js=js.replace(/const sleep = ms => .*/,'const sleep=async()=>{};');
if(process.argv[3]) for(const [a,b] of require(require('path').resolve(process.argv[3]))){ if(!js.includes(a)) throw 'absent: '+a.slice(0,60); js=js.replace(a,b); }
globalThis.BOTH_AI=true;
let seed=+process.env.SEED||12345; Math.random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
eval(js);
const E=globalThis.ENGINE,K=Object.keys(E.CASTES).filter(k=>k!=='neu');
const D=K.flatMap(k=>[[k],...K.filter(l=>l!==k).map(l=>[k,l])]); // 36 decks (hybrides ordonnés : 1re caste = pouvoir)
const st={},add=(k,w)=>{st[k]??={w:0,g:0};st[k].g++;st[k].w+=w;};
(async()=>{ let first=0,n=0,turns=0;
 for(let r=0;r<R;r++)for(const a of D)for(const b of D){
  const g=await new Promise(res=>{globalThis.ONEND=res;E.newGame(a,b)});
  n++; turns+=g.turn; if(g.winner===g.p[0])first++;
  for(const [d,p] of [[a,g.p[0]],[b,g.p[1]]]){ const w=g.winner===p?1:g.winner?0:.5;
    add('pouvoir:'+d[0],w); for(const c of d) add('présence:'+c,w);
    add((d.length===1?'mono:':'hyb:')+d[0],w); if(d.length===2) add('paire:'+[...d].sort().join('+'),w); }
 }
 const pct=k=>(100*st[k].w/st[k].g).toFixed(1);
 console.log(`parties ${n}, tours moyens ${(turns/n).toFixed(1)}, 1er joueur ${(100*first/n).toFixed(1)}%`);
 for(const t of ['pouvoir','présence','mono','hyb']) console.log(t.padEnd(9), K.map(k=>k+' '+pct(t+':'+k)).join('  '));
 if(process.env.PAIRES) console.log(Object.keys(st).filter(k=>k.startsWith('paire')).sort((x,y)=>pct(y)-pct(x)).map(k=>k.slice(6)+' '+pct(k)).join('  '));
})();
