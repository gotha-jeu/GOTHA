// Mode Collection : règles des decks construits, decks de départ, deck de l'IA, Gouvernement de coalition.
// Usage, depuis le dépôt : node outils/decks.js
const assert=require('node:assert/strict');
const html=require('fs').readFileSync(__dirname+'/../jeu/index.html','utf8');
const js=html.slice(html.lastIndexOf('<script>')+8,html.lastIndexOf('</script>'));
function test(){
 const K=Object.keys(CASTES).filter(k=>k!=='neu');
 // règles
 const base=['p1','p1','p2','p2','p3','p3','p4','p4','p5','p5','p6','p6','p7','p7','p8','p8','pL1','pL2','n1','n1','n2','n2','n3','n3','n4','n4','n5','n5','n6','n6'];
 assert(deckCheck(base).ok); assert.deepEqual(deckCheck(base).castes,['pol']);
 assert(!deckCheck(base.slice(1)).ok, '29 cartes');
 assert(!deckCheck([...base,'pL1']).ok, 'deux légendaires identiques');
 assert(!deckCheck([...base,'p1']).ok, 'trois exemplaires');
 assert(!deckCheck([...base,'b1']).ok, 'pont générique en mono-caste');
 assert(!deckCheck([...base,'t_cons']).ok, 'jeton');
 assert(!deckCheck(Array(30).fill('n1')).ok);
 assert(!deckCheck(Array.from({length:41},(_, i)=>base[i%30])).ok, '41 cartes');
 assert(!deckCheck(base,{p1:1}).ok, 'possession');
 const coal=[...base.slice(0,10),'m1','m1','m2','m2','j1','j1','j2','j2',...base.slice(18),'b1'];
 assert.deepEqual(deckCastes(coal,'med'),['med','pol','jur']);
 // deck de l'IA
 for(let i=0;i<300;i++){ const ks=i%2?[K[i%6]]:[K[i%6],K[(i+1+i%5)%6]]; const c=deckCheck(builtDeck(ks)); assert(c.ok, ks+' '+c.errs); assert.deepEqual(new Set(c.castes),new Set(ks)); }
 // decks de départ : édition de base, 32 cartes, jouables
 assert.equal(BASE_SET.length,78);
 const own={}; for(const id of BASE_SET) own[id]=maxCopies(CARDS[id]);
 for(const k of K){ const d=starterDeck(k), c=deckCheck(d,own); assert(c.ok,k+' '+c.errs); assert.equal(d.length,32); assert.deepEqual(c.castes,[k]); }
 // partie avec decks construits et coalition
 globalThis.ONEND=()=>{};
 newGame(['med'],['pol'],{decks:[coal,base]});
 const p=G.p[0]; assert.deepEqual(p.castes,['med','pol','jur']); assert.equal(p.deck.length+p.hand.length-(p.hand.some(c=>c.id==='n0')?1:0),coal.length);
 assert(coalition(p)); assert(!coalition(G.p[1]));
 const seen=[]; for(let t=1;t<=7;t++){ G.turn=t; G.cur=t%2?0:1; if(G.cur===0) seen.push(powerCaste(p)); }
 assert.deepEqual(seen,['med','pol','jur','med']);
 console.log('OK · règles des decks, 300 decks d’IA, 6 decks de départ, coalition');
}
eval(js.replace('globalThis.ENGINE =', '('+test.toString()+')();globalThis.ENGINE ='));
