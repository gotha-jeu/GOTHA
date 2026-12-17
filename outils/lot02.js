const assert=require('node:assert/strict');
const html=require('fs').readFileSync(__dirname+'/../jeu/index.html','utf8');
const js=html.slice(html.lastIndexOf('<script>')+8,html.lastIndexOf('</script>'));
function test(){
 const keys=['pol','ing','art','med','aff','jur'];
 for(const [i,k] of keys.entries())for(const l of keys.slice(i))assert.equal(buildDeck(k===l?[k]:[k,l]).length,40);
 let p,q;
 function reset(){p=mkP(0,'A',['pol'],false);q=mkP(1,'B',['art'],false);G={p:[p,q],log:[],cur:0,turn:1};p.mana=15;}
 function put(id,t){const c=card(id);p.hand.push(c);play(p,c,t)}
 reset();put('p10');assert.equal(p.board.length,2);
 reset();let m=summon(p,'p1');put('p10');assert.equal(p.board.length,4);put('p11',m);assert.equal(atk(m),3);assert.equal(atk(p.board[1]),2);
 reset();for(let i=0;i<4;i++)summon(p,'f1');put('f10');assert.equal(p.hand.length,1);assert.equal(p.mana,16);
 reset();m=summon(p,'f4');put('f11',m);assert.equal(p.armor,3);assert.equal(cost(p,p.hand[0]),2);assert.equal(p.board.length,0);
 reset();m=summon(q,'j6');put('j10',m);assert.equal(m.kw.size,0);assert.equal(atk(m),2);summon(q,'a1');put('j11');assert.equal(p.armor,2);assert(q.board.every(m=>m.frozen));
 reset();put('m10');assert(buzz(p));assert.equal(p.hand.length,1);assert.equal(q.hand.length,1);
 m=summon(q,'p6');put('m11',m);assert.equal(q.hp,28);assert.equal(m.hp,1);
 reset();m=summon(q,'p6');put('m11',m);assert.equal(q.hp,30);
 reset();m=summon(p,'p6');buff(m,1,1);put('i10',m);assert.equal(p.hand[0].id,'p6');assert.equal(cost(p,p.hand[0]),1);assert.equal(p.hand[0].d.a,3);assert.equal(p.board.length,1);
 reset();m=summon(p,'p6');put('i11',m);assert(m.kw.has('taunt'));assert.equal(atk(m),5);assert.equal(m.hp,4);
 reset();m=summon(p,'m1');put('i11',m);assert.equal(p.board.length,0);
 reset();m=summon(p,'a2');put('a10',m);assert.equal(p.hand[0].id,'a2');assert.equal(p.board[0].id,'t_fan');
 put('a11');assert.deepEqual(p.board.map(m=>m.id),['t_fan','t_muse','t_fan']);
 reset();put('a11');assert.equal(p.board.length,1);
 console.log('OK · Douze actions et 21 compositions de deck');
}
eval(js.replace('globalThis.ENGINE =', '('+test.toString()+')();globalThis.ENGINE ='));
