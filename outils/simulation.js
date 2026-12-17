// Simulateur IA contre IA. Usage, depuis le dossier GOTHA : node outils/simulation.js 500
const fs=require('fs');
const html=fs.readFileSync(require('path').join(__dirname,'..','jeu','index.html'),'utf8');
const js=html.slice(html.lastIndexOf('<script>')+8, html.lastIndexOf('</script>'));
globalThis.BOTH_AI=true;
eval(js);
const E=globalThis.ENGINE;
const ks=Object.keys(E.CASTES).filter(k=>k!=='neu');
const stats={};const decks=[];
for(const a of ks){decks.push([a]);}
for(let i=0;i<ks.length;i++)for(let j=i+1;j<ks.length;j++)decks.push([ks[i],ks[j]]);
// check deck sizes
for(const d of decks){const n=E.buildDeck(d).length; if(n!==40) console.log('DECK SIZE',d,n);}
let games=0, errors=0, draws=0, turnsTot=0;
const N=+process.argv[2]||600;
function one(){return new Promise(res=>{
  const A=decks[Math.floor(Math.random()*decks.length)], B=decks[Math.floor(Math.random()*decks.length)];
  const to=setTimeout(()=>{console.log('TIMEOUT',A,B,E.G.turn);res();},5000);
  globalThis.ONEND=G=>{clearTimeout(to);games++;turnsTot+=G.turn;
    const w=G.winner; if(!w){draws++;}
    for(const [d,p] of [[A,G.p[0]],[B,G.p[1]]]){const k=d.join('+');stats[k]=stats[k]||{w:0,g:0};stats[k].g++;if(w===p)stats[k].w++;
      for(const c of d){const kk='~'+c;stats[kk]=stats[kk]||{w:0,g:0};stats[kk].g++;if(w===p)stats[kk].w++;}}
    res();};
  try{E.newGame(A,B);}catch(e){errors++;console.log('ERR',e.stack);clearTimeout(to);res();}
});}
process.on('unhandledRejection',e=>{errors++;console.log('UNHANDLED',e.stack);});
(async()=>{for(let i=0;i<N;i++)await one();
 console.log({games,errors,draws,avgTurns:(turnsTot/games).toFixed(1)});
 const rows=Object.entries(stats).filter(([k])=>k.startsWith('~')||!k.includes('+')).map(([k,v])=>[k,v.g,(100*v.w/v.g).toFixed(0)+'%']);
 console.log(rows.map(r=>r.join(' ')).join('\n'));
 process.exit(0);})();
