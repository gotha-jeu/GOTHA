#!/usr/bin/env python3
"""Tests de bout en bout de GOTHA (Playwright + Chromium).

Usage, depuis la racine du dépôt :
    pip install playwright && python3 -m playwright install chromium
    python3 tests/e2e.py            # toutes les suites
    python3 tests/e2e.py solo net   # suites choisies : solo, local, galerie, net

Le script sert le dépôt en HTTP local, crée une copie temporaire jeu/.test.html
qui expose l'état du jeu (window.__T), lance les suites puis supprime la copie.
Le fichier jeu/index.html n'est jamais modifié.
Captures dans tests/captures/ (ignoré par git).
"""
import asyncio, functools, http.server, json, os, socket, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / 'tests' / 'captures'
TEST_FILE = ROOT / 'jeu' / '.test.html'
WIDTHS = [(320, 640), (390, 844), (844, 390), (1440, 900)]


def make_test_copy():
    s = (ROOT / 'jeu' / 'index.html').read_text(encoding='utf-8')
    hook = "  document.addEventListener('keydown', e => {"
    assert s.count(hook) == 1, "point d'ancrage du hook de test introuvable dans index.html"
    TEST_FILE.write_text(s.replace(hook, "  window.__T={get G(){return G}, NET, get ACC(){return ACC}};\n" + hook), encoding='utf-8')


def serve():
    sock = socket.socket(); sock.bind(('127.0.0.1', 0)); port = sock.getsockname()[1]; sock.close()
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f'http://127.0.0.1:{port}/jeu/.test.html'


async def new_page(b, w, h, errs, tag=''):
    ctx = await b.new_context(viewport={'width': w, 'height': h}, has_touch=w < 900,
                              is_mobile=w < 500, device_scale_factor=2 if w < 500 else 1)
    pg = await ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(f'{tag}JS {e}'))
    pg.on('console', lambda m: errs.append(f'{tag}console {m.text}') if m.type == 'error' else None)
    pg.on('response', lambda r: errs.append(f'{tag}HTTP {r.status} {r.url}') if r.status >= 400 else None)
    return ctx, pg


async def overflow(pg, tag, errs):
    ov = await pg.evaluate("document.documentElement.scrollWidth-innerWidth")
    if ov > 1: errs.append(f'{tag} : débordement horizontal de {ov}px')


async def idle(pg):
    for _ in range(75):
        if await pg.locator('#endBtn:not([disabled])').count(): return
        await pg.wait_for_timeout(200)


async def click_visible(pg, loc):
    """Clique sur une partie visible de la carte, comme un joueur : dans l'éventail mobile,
    les cartes se chevauchent et le centre d'une carte peut être recouvert par la suivante."""
    pt = await loc.evaluate("""el => { const r = el.getBoundingClientRect();
      for (const fy of [.35, .5, .2, .7]) for (let fx = .05; fx <= .95; fx += .05) {
        const x = r.left + r.width * fx, y = r.top + r.height * fy, h = document.elementFromPoint(x, y);
        if (h && h.closest('[data-h]') === el) return [x, y]; }
      return null; }""")
    if pt: await pg.mouse.click(*pt)
    else: await loc.click()


async def play_turn(pg, attacks=3):
    """Joue une carte jouable puis attaque avec les collaborateurs prêts."""
    for _ in range(3):
        c = pg.locator('#hand .card.ok')
        if not await c.count(): break
        await c.first.scroll_into_view_if_needed(); await click_visible(pg, c.first); await pg.wait_for_timeout(150)
        if await pg.locator('#hand .card.sel').count(): await click_visible(pg, pg.locator('#hand .card.sel').first)
        await pg.wait_for_timeout(300)
        if await pg.locator('#table .tgt').count(): await pg.locator('#table .tgt').first.click()
        await idle(pg)
    for _ in range(attacks):
        m = pg.locator('#b0 .min.ready')
        if not await m.count(): break
        await m.first.click(); await pg.wait_for_timeout(150)
        if not await pg.locator('#table .tgt').count(): break
        await pg.locator('#table .tgt').last.click(); await idle(pg)
    await pg.keyboard.press('Escape')


# ---------- suites ----------
async def suite_solo(b, url):
    """Contre l'IA, aux quatre largeurs de référence."""
    res = {}
    async def one(w, h):
        errs = []; ctx, pg = await new_page(b, w, h, errs)
        await pg.goto(url); await pg.wait_for_timeout(1500)
        if not await pg.evaluate("document.fonts.check('700 20px \"Barlow Condensed\"')"): errs.append('police non chargée')
        await overflow(pg, 'accueil', errs); await pg.screenshot(path=str(SHOTS / f'solo-{w}-accueil.png'))
        await pg.click('#spd'); await pg.click('#spd')
        await pg.click('[data-c=med]'); await pg.click('[data-c=pol]'); await pg.click('#goBtn'); await pg.wait_for_timeout(2500)
        for turn in range(7):
            try:
                await pg.wait_for_function("window.__T.G.over || window.__T.G.cur===0 && !document.querySelector('#endBtn').disabled", timeout=45000)
            except Exception:
                errs.append(f'bloqué au tour {turn}'); break
            if await pg.evaluate("window.__T.G.over"): break
            await play_turn(pg)
            if turn == 2:
                await overflow(pg, 'partie', errs); await pg.screenshot(path=str(SHOTS / f'solo-{w}-partie.png'))
                await pg.click('#journalBtn'); await pg.wait_for_timeout(400)
                if await pg.locator('#ov p').count() < 2: errs.append('compte rendu vide')
                await pg.keyboard.press('Escape')
                await pg.click('#hs1 .hero'); await pg.wait_for_timeout(400)
                hp = await pg.evaluate("(()=>{const e=document.querySelector('#insp .hpic');return e?e.getBoundingClientRect().height:0})()")
                if hp and hp < 100: errs.append(f'portrait de la fiche écrasé ({hp:.0f}px)')
                await pg.screenshot(path=str(SHOTS / f'solo-{w}-fiche.png')); await pg.keyboard.press('Escape')
            if await pg.locator('#endBtn:not([disabled])').count(): await pg.click('#endBtn')
            await pg.wait_for_timeout(800)
        res[w] = {'erreurs': errs, 'tour': await pg.evaluate("window.__T.G.turn")}
        await ctx.close()
    await asyncio.gather(*[one(w, h) for w, h in WIDTHS])
    return res


async def suite_galerie(b, url):
    """Galerie (recherche, filtre, retour avec état conservé) et règles (4 chapitres)."""
    res = {}
    async def one(w, h):
        errs = []; ctx, pg = await new_page(b, w, h, errs)
        await pg.goto(url); await pg.wait_for_timeout(1200)
        await pg.click('.ibar [data-ui=gal]'); await pg.wait_for_timeout(1000)
        await pg.fill('#findCard', 'garde'); await pg.wait_for_timeout(250)
        n1 = await pg.locator('#matches').text_content()
        await pg.locator('.collection [data-g]:visible').first.click(); await pg.wait_for_timeout(600)
        back = pg.locator('#ov button:has-text("Retour")')
        kept = None
        if await back.count():
            await back.first.click(); await pg.wait_for_timeout(400)
            kept = await pg.input_value('#findCard')
        if kept != 'garde': errs.append('la recherche n’est pas conservée au retour de la carte agrandie')
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        await pg.click('.ibar [data-ui=rules]'); await pg.wait_for_timeout(300); ch = []
        for i in range(4):
            await pg.click(f'[data-ui=chapter][data-page="{i}"]'); await pg.wait_for_timeout(120)
            ch.append(await pg.locator('.guide section:visible h3').first.text_content())
        if len(set(ch)) != 4: errs.append(f'chapitres des règles : {ch}')
        res[w] = {'erreurs': errs, 'recherche « garde »': n1}
        await ctx.close()
    await asyncio.gather(*[one(w, h) for w, h in WIDTHS[::3] + WIDTHS[1:2]])
    return res


async def suite_local(b, url):
    """Deux joueurs sur le même appareil : l'écran de passage doit apparaître à chaque tour."""
    errs = []; ctx, pg = await new_page(b, 390, 844, errs)
    await pg.goto(url); await pg.wait_for_timeout(1200)
    await pg.click('[data-mode=hot]'); await pg.click('[data-sub=local]')
    await pg.click('[data-c=art]'); await pg.click('#goBtn'); await pg.click('[data-c=jur]'); await pg.click('#goBtn')
    await pg.wait_for_timeout(1500); seen = []
    for _ in range(4):
        ok = await pg.locator('#passGo').count(); seen.append(bool(ok))
        if ok: await pg.click('#passGo'); await pg.wait_for_timeout(600)
        await play_turn(pg, attacks=1)
        if await pg.locator('#endBtn:not([disabled])').count(): await pg.click('#endBtn')
        await pg.wait_for_timeout(1500)
    if not all(seen): errs.append(f'écran de passage manquant : {seen}')
    await ctx.close()
    return {'erreurs': errs, 'passages': seen}


async def suite_net(b, url):
    """En ligne via BroadcastChannel (?bc=1) : miroir, main cachée, rechargement de l’invité puis de l’hôte, fin, revanche."""
    url += '?bc=1'; errs = []; R = {}
    ctx = await b.new_context()
    H = await ctx.new_page(); await H.set_viewport_size({'width': 1440, 'height': 900})
    Gp = await ctx.new_page(); await Gp.set_viewport_size({'width': 390, 'height': 844})
    for n, pg in (('hôte ', H), ('invité ', Gp)):
        pg.on('pageerror', lambda e, n=n: errs.append(n + 'JS ' + str(e)))
        pg.on('console', lambda m, n=n: errs.append(n + m.text) if m.type == 'error' else None)
    snap = lambda pg: pg.evaluate("({s:[...document.querySelectorAll('#hs0 .seal,#hs1 .seal')].map(e=>e.textContent.trim()),b0:[...document.querySelectorAll('#b0 .min')].map(e=>e.title),b1:[...document.querySelectorAll('#b1 .min')].map(e=>e.title)})")
    async def mirror():
        h, g = await snap(H), await snap(Gp)
        return h['s'] == g['s'][::-1] and h['b0'] == g['b1'] and h['b1'] == g['b0']
    async def join():
        await Gp.fill('#n1', 'Valérie'); await Gp.click('[data-c=aff]'); await Gp.click('[data-c=jur]'); await Gp.click('#goBtn')
    await H.goto(url); await H.wait_for_timeout(1200)
    await H.click('[data-mode=hot]'); await H.click('[data-sub=net]'); await H.click('[data-role=host]')
    await H.fill('#n1', 'Arthur'); await H.click('[data-c=med]'); await H.click('#goBtn'); await H.wait_for_timeout(1500)
    code = (await H.locator('.bigcode').inner_text()).strip().replace(' ', '')
    await Gp.goto(url + '#partie-' + code); await Gp.wait_for_timeout(1200); await join(); await Gp.wait_for_timeout(3500)
    R['lancement'] = [await H.locator('#game').is_visible(), await Gp.locator('#game').is_visible()]
    R['main hôte cachée'] = await Gp.evaluate("window.__T.G.p.filter(p=>p.i!==window.__T.G.view).every(p=>p.hand.every(c=>c.id===null && c.d===null))")
    mir = []
    for _ in range(6):
        for pg in (H, Gp):
            if await pg.locator('#endBtn:not([disabled])').count():
                await play_turn(pg, attacks=1)
                if await pg.locator('#endBtn:not([disabled])').count(): await pg.click('#endBtn')
                await pg.wait_for_timeout(1800)
        await H.wait_for_timeout(1000); mir.append(await mirror())
    R['miroir par tour'] = mir
    # Rechargements : chacun reprend la partie de son onglet, sans rien ressaisir.
    await Gp.reload(); await Gp.wait_for_timeout(5000)
    R['reconnexion invité'] = await Gp.locator('#game').is_visible() and await mirror()
    before = await H.evaluate("(()=>{const G=window.__T.G;return JSON.stringify(G.p.map(p=>[p.hp,p.deck.length,p.hand.map(c=>c.id),p.board.map(m=>m.id+m.hp)]))})()")
    await H.reload(); await H.wait_for_timeout(5000)
    after = await H.evaluate("(()=>{const G=window.__T.G;return G?JSON.stringify(G.p.map(p=>[p.hp,p.deck.length,p.hand.map(c=>c.id),p.board.map(m=>m.id+m.hp)])):null})()")
    R['reprise hôte'] = await H.locator('#game').is_visible() and before == after and await mirror()
    mir2 = []
    for _ in range(2):
        for pg in (H, Gp):
            if await pg.locator('#endBtn:not([disabled])').count():
                await play_turn(pg, attacks=1)
                if await pg.locator('#endBtn:not([disabled])').count(): await pg.click('#endBtn')
                await pg.wait_for_timeout(1800)
        await H.wait_for_timeout(1000); mir2.append(await mirror())
    R['jeu après reprise'] = mir2
    for _ in range(3):
        if await H.evaluate("window.__T.G.cur===0"): break
        if await Gp.locator('#endBtn:not([disabled])').count(): await Gp.keyboard.press('Escape'); await Gp.click('#endBtn')
        await H.wait_for_timeout(3000)
    await H.evaluate("(()=>{const G=window.__T.G;G.p[1].hp=2;G.p[1].armor=0;G.p[0].mana=Math.max(G.p[0].mana,2);})()")
    await H.keyboard.press('Escape'); await H.click('#pw0 button'); await H.wait_for_timeout(500)
    if await H.locator('#table .tgt').count(): await H.locator('#table .tgt').first.click()
    await H.wait_for_timeout(5000)
    R['verdicts'] = [await (pg.locator('.modal.verdict h2').text_content()) if await pg.locator('.modal.verdict').count() else None for pg in (H, Gp)]
    if await Gp.locator('[data-ui=again]').count(): await Gp.click('[data-ui=again]')
    await H.wait_for_timeout(5000)
    R['revanche'] = await H.evaluate("!window.__T.G.over && window.__T.G.turn<=2") and await Gp.evaluate("!window.__T.G.over")
    await H.screenshot(path=str(SHOTS / 'net-hote.png')); await Gp.screenshot(path=str(SHOTS / 'net-invite.png'))
    if not all(R['lancement']): errs.append('partie non lancée des deux côtés')
    if not R['main hôte cachée']: errs.append('la main de l’hôte est visible chez l’invité')
    if not all(mir): errs.append(f'états divergents : {mir}')
    if not R['reconnexion invité']: errs.append('reconnexion de l’invité échouée')
    if not R['reprise hôte']: errs.append('reprise de l’hôte après rechargement échouée')
    if not all(mir2): errs.append(f'états divergents après la reprise : {mir2}')
    if None in R['verdicts']: errs.append(f'verdict manquant : {R["verdicts"]}')
    if not R['revanche']: errs.append('revanche non relancée')
    await ctx.close()
    R['erreurs'] = errs
    return R


async def suite_reprise(b, url):
    """Rechargement en pleine partie, contre l'IA puis à deux sur le même appareil : la partie reprend à l'identique."""
    errs = []; R = {}
    state = "(()=>{const G=window.__T.G;return G?JSON.stringify([G.turn,G.cur,G.p.map(p=>[p.hp,p.armor,p.mana,p.deck.map(c=>c.id),p.hand.map(c=>c.id+c.mod),p.board.map(m=>[m.id,m.atk,m.hp,[...m.kw]])])]):null})()"
    async def ready(pg):
        await pg.wait_for_function("window.__T.G && (window.__T.G.over || !document.querySelector('#endBtn').disabled || document.querySelector('#passGo'))", timeout=45000)
    # Contre l'IA
    ctx, pg = await new_page(b, 390, 844, errs, 'IA ')
    await pg.goto(url); await pg.wait_for_timeout(1200)
    await pg.click('[data-c=ing]'); await pg.click('[data-c=aff]'); await pg.click('#goBtn')
    for _ in range(3):
        await ready(pg); await play_turn(pg, attacks=2)
        if await pg.locator('#endBtn:not([disabled])').count(): await pg.click('#endBtn')
    await ready(pg); before = await pg.evaluate(state)
    await pg.reload(); await pg.wait_for_timeout(2000); await ready(pg)
    R['IA, mon tour'] = await pg.locator('#game').is_visible() and before == await pg.evaluate(state)
    # Rechargement pendant le tour de l'IA : elle doit le terminer, puis la main revient au joueur
    await pg.click('#endBtn'); await pg.wait_for_timeout(300); await pg.reload(); await pg.wait_for_timeout(1500)
    try: await ready(pg); R['IA, son tour'] = await pg.evaluate("window.__T.G.over || window.__T.G.cur===0")
    except Exception: R['IA, son tour'] = False
    for _ in range(2):
        await ready(pg)
        if await pg.evaluate("window.__T.G.over"): break
        await play_turn(pg, attacks=2)
        if await pg.locator('#endBtn:not([disabled])').count(): await pg.click('#endBtn')
    R['IA, suite'] = await pg.evaluate("window.__T.G.turn")
    await pg.click('[data-ui=new]'); await pg.wait_for_timeout(500); await pg.reload(); await pg.wait_for_timeout(1500)
    R['IA, accueil après abandon'] = await pg.locator('#start').is_visible()
    await ctx.close()
    # Deux joueurs sur le même appareil
    ctx, pg = await new_page(b, 390, 844, errs, 'local ')
    await pg.goto(url); await pg.wait_for_timeout(1200)
    await pg.click('[data-mode=hot]'); await pg.click('[data-sub=local]')
    await pg.click('[data-c=art]'); await pg.click('#goBtn'); await pg.click('[data-c=jur]'); await pg.click('#goBtn'); await pg.wait_for_timeout(1200)
    for _ in range(3):
        if await pg.locator('#passGo').count(): await pg.click('#passGo'); await pg.wait_for_timeout(500)
        await play_turn(pg, attacks=1)
        if await pg.locator('#endBtn:not([disabled])').count(): await pg.click('#endBtn')
        await pg.wait_for_timeout(1200)
    before = await pg.evaluate(state)
    await pg.reload(); await pg.wait_for_timeout(2000)
    R['local, main cachée'] = await pg.locator('#passGo').count() == 1
    R['local, identique'] = before == await pg.evaluate(state)
    await pg.click('#passGo'); await pg.wait_for_timeout(500); await play_turn(pg, attacks=1)
    if await pg.locator('#endBtn:not([disabled])').count(): await pg.click('#endBtn')
    await pg.wait_for_timeout(1500)
    R['local, suite'] = await pg.locator('#passGo').count() == 1
    await ctx.close()
    for k, v in R.items():
        if v is False: errs.append(f'échec : {k}')
    R['erreurs'] = errs
    return R


async def suite_collection(b, url):
    """Mode Collection : compte local, decks de départ, éditeur, coalition, partie contre l'IA, même appareil et en ligne."""
    errs = []; R = {}
    ctx = await b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2)
    pg = await ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(f'JS {e}')); pg.on('console', lambda m: errs.append(f'console {m.text}') if m.type == 'error' else None)
    await pg.goto(url); await pg.wait_for_timeout(1200)
    R['mode libre par défaut'] = await pg.locator('#picks [data-c]').count() == 6
    await pg.click('[data-fmt=collection]'); await pg.fill('#accName', 'Testeur'); await pg.click('[data-ui=accok]'); await pg.wait_for_timeout(500)
    R['decks de départ'] = await pg.locator('#picks [data-deck]:not(.ko)').count() == 6
    # éditeur : deck de coalition (Politique, Médias, Juriste)
    await pg.click('#picks [data-ui=coll]'); await pg.click('[data-ui=coll][data-tab=decks]'); await pg.click('.dgrid [data-ui=dkedit][data-id="0"]'); await pg.wait_for_timeout(600)
    for i in ['p1', 'p2', 'p3', 'p4', 'p5', 'm1', 'm2', 'm3', 'm4', 'm5', 'j1', 'j2', 'j3', 'j4', 'j5']:
        for _ in range(3):  # le troisième clic doit être refusé
            el = pg.locator(f'[data-add="{i}"]'); await el.scroll_into_view_if_needed(); await el.click()
    n = await pg.evaluate("window.__T.ACC && document.querySelector('#edList .edsum b').textContent")
    R['éditeur : deux exemplaires au plus'] = n == '30'
    await pg.fill('#dkName', 'Union nationale'); await pg.locator('[data-ui=dksave]').last.click(); await pg.wait_for_timeout(400)
    await pg.click('[data-ui=collclose]'); await pg.wait_for_timeout(300)
    await pg.locator('#picks [data-deck]').last.click()
    R['deck de coalition jouable'] = not await pg.locator('#goBtn').is_disabled()
    await pg.click('#spd'); await pg.click('#spd'); await pg.click('#goBtn'); await pg.wait_for_timeout(1500)
    R['partie : castes du deck'] = await pg.evaluate("window.__T.G.p[0].castes.join('+')") == 'pol+jur+med'
    await idle(pg); await play_turn(pg, attacks=1)
    if await pg.locator('#endBtn:not([disabled])').count(): await pg.click('#endBtn')
    await idle(pg)
    before = await pg.evaluate("JSON.stringify(window.__T.G.p.map(p=>[p.castes,p.deck.map(c=>c.id)]))")
    await pg.reload(); await pg.wait_for_timeout(2000)
    R['reprise avec le deck'] = before == await pg.evaluate("window.__T.G && JSON.stringify(window.__T.G.p.map(p=>[p.castes,p.deck.map(c=>c.id)]))")
    await pg.click('[data-ui=new]'); await pg.wait_for_timeout(500)
    R['compte conservé'] = await pg.locator('#picks [data-deck]').count() == 7
    # paquets, broyeuse, Fonds secrets, missions
    await pg.evaluate("window.__T.ACC.gagnes = 1")
    await pg.click('#picks [data-ui=coll]'); await pg.wait_for_timeout(400)
    before = await pg.evaluate("Object.values(window.__T.ACC.cartes).reduce((a,b)=>a+b,0) + window.__T.ACC.fonds")
    await pg.click('.packzone [data-ui=pkopen]'); await pg.wait_for_timeout(400)
    await pg.click('[data-ui=pkall]'); await pg.wait_for_timeout(1500)
    R['paquet : cinq cartes retournées'] = await pg.locator('.pkc.on').count() == 5
    after = await pg.evaluate("({n:Object.values(window.__T.ACC.cartes).reduce((a,b)=>a+b,0), f:window.__T.ACC.fonds, p:window.__T.ACC.jour + window.__T.ACC.gagnes})")
    R['paquet : cartes ou Fonds secrets'] = after['n'] + after['f'] > before and after['p'] == 1
    await pg.click('.acts [data-ui=coll][data-tab=cartes]'); await pg.click('[data-ui=coll][data-tab=missions]'); await pg.wait_for_timeout(300)
    R['missions : trois du jour'] = await pg.locator('.mis').first.locator('li').count() == 3
    await pg.locator('[data-ui=misrr]').first.click(); await pg.wait_for_timeout(200)
    R['missions : une seule relance'] = await pg.locator('[data-ui=misrr]').count() == 0
    await pg.evaluate("window.__T.ACC.fonds = 1600")
    await pg.click('[data-ui=coll][data-tab=cartes]'); await pg.select_option('#cOwn', '0'); await pg.wait_for_timeout(200)
    await pg.locator('[data-cz]:visible').first.click(); await pg.click('[data-ui=craft]'); await pg.wait_for_timeout(200)
    R['fabrication'] = await pg.evaluate("window.__T.ACC.fonds < 1600 && !!window.__T.ACC.expl.atelier")
    await pg.reload(); await pg.wait_for_timeout(1200)
    R['progression conservée'] = await pg.evaluate("window.__T.ACC.ouverts === 1 && !!window.__T.ACC.expl.atelier && window.__T.ACC.mis.rr")
    # même appareil : deux decks de la collection
    await pg.click('[data-mode=hot]'); await pg.click('[data-sub=local]')
    await pg.locator('#picks [data-deck]').nth(0).click(); await pg.click('#goBtn')
    await pg.locator('#picks [data-deck]').nth(4).click(); await pg.click('#goBtn'); await pg.wait_for_timeout(1200)
    R['même appareil'] = await pg.locator('#passGo').count() == 1 and await pg.evaluate("window.__T.G.p.map(p=>p.castes.join('+')).join(' / ')") == 'pol / jur'
    await ctx.close()
    # en ligne : l'hôte joue un deck de sa collection, l'invité le mode libre
    ctx = await b.new_context(); H = await ctx.new_page(); Gp = await ctx.new_page()
    for n_, q in (('hôte ', H), ('invité ', Gp)):
        q.on('pageerror', lambda e, n_=n_: errs.append(n_ + 'JS ' + str(e)))
    u = url + '?bc=1'
    await H.goto(u); await H.wait_for_timeout(1000)
    await H.click('[data-fmt=collection]'); await H.fill('#accName', 'Hôte'); await H.click('[data-ui=accok]'); await H.wait_for_timeout(300)
    await H.click('[data-mode=hot]'); await H.click('[data-sub=net]'); await H.click('[data-role=host]')
    await H.locator('#picks [data-deck]').nth(5).click(); await H.click('#goBtn'); await H.wait_for_timeout(1500)
    code = (await H.locator('.bigcode').inner_text()).strip()
    await Gp.goto(u + '#partie-' + code); await Gp.wait_for_timeout(1000)
    await Gp.click('[data-fmt=libre]'); await Gp.fill('#n1', 'Invitée'); await Gp.click('[data-c=art]'); await Gp.click('#goBtn'); await Gp.wait_for_timeout(3500)
    st = await H.evaluate("(()=>{const G=window.__T.G;return G&&G.p.map(p=>[p.castes.join('+'),p.deck.length+p.hand.filter(c=>c.id!=='n0').length])})()")
    R['en ligne : deck de collection contre mode libre'] = st == [['med', 32], ['art', 40]] and await Gp.locator('#game').is_visible()
    await ctx.close()
    # en ligne : les deux joueurs avec un deck de collection (même navigateur, donc même compte)
    ctx = await b.new_context(); H = await ctx.new_page(); Gp = await ctx.new_page()
    await H.goto(u); await H.wait_for_timeout(1000)
    await H.click('[data-fmt=collection]'); await H.fill('#accName', 'Hôte'); await H.click('[data-ui=accok]'); await H.wait_for_timeout(300)
    await H.click('[data-mode=hot]'); await H.click('[data-sub=net]'); await H.click('[data-role=host]')
    await H.locator('#picks [data-deck]').nth(1).click(); await H.click('#goBtn'); await H.wait_for_timeout(1500)
    code = (await H.locator('.bigcode').inner_text()).strip()
    await Gp.goto(u + '#partie-' + code); await Gp.wait_for_timeout(1000)
    await Gp.fill('#n1', 'Invitée'); await Gp.locator('#picks [data-deck]').nth(3).click(); await Gp.click('#goBtn'); await Gp.wait_for_timeout(3500)
    st = await H.evaluate("(()=>{const G=window.__T.G;return G&&G.p.map(p=>[p.castes.join('+'),p.deck.length+p.hand.filter(c=>c.id!=='n0').length])})()")
    R['en ligne : deux decks de collection'] = st == [['ing', 32], ['aff', 32]] and await Gp.locator('#game').is_visible()
    await ctx.close()
    for k, v in R.items():
        if v is False: errs.append(f'échec : {k}')
    R['erreurs'] = errs
    return R


SUITES = {'solo': suite_solo, 'galerie': suite_galerie, 'local': suite_local, 'reprise': suite_reprise, 'collection': suite_collection, 'net': suite_net}


async def main(names):
    SHOTS.mkdir(parents=True, exist_ok=True); make_test_copy(); srv, url = serve(); out = {}; ok = True
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for n in names:
                print(f'— {n}…', flush=True); r = await SUITES[n](b, url); out[n] = r
                errs = [e for v in (r.values() if n in ('solo', 'galerie') else [r]) for e in v.get('erreurs', [])]
                ok &= not errs; print('  OK' if not errs else '  ÉCHEC : ' + ' | '.join(errs[:6]), flush=True)
            await b.close()
    finally:
        TEST_FILE.unlink(missing_ok=True); srv.shutdown()
    (SHOTS / 'resultats.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('Tout est vert.' if ok else 'Des tests ont échoué : voir tests/captures/resultats.json')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1:] or list(SUITES)))
