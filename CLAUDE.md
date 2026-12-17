# GOTHA — consignes pour Claude

Jeu de cartes satirique dans les coulisses du pouvoir, sur le modèle de Hearthstone. Sous-titre : « Pour monter, il faut bien marcher sur quelqu'un. » L'auteur du jeu décide en dernier ressort.

## Règles de travail

- **Toujours répondre en français.**
- **La direction artistique est définitive.** Elle a été réalisée avec ChatGPT et validée par l'auteur le 16 décembre 2026. Ne modifier ni couleurs, ni cadres, ni typographie, ni disposition, ni animations, ni images sans son accord explicite. Un bug de mise en page peut se corriger, à condition de garder le rendu visé, puis de le signaler.
- **Contenu** : tous les personnages sont des archétypes fictifs. Aucun nom ni aucune illustration ne doit évoquer une personne réelle identifiable, chefs de caste compris.
- Le message de commit dit le **pourquoi**. Une branche par chantier.
- Avant de livrer, lancer `node outils/simulation.js 300` (moteur) et `python3 tests/e2e.py` (interface, mobile, multijoueur). Les deux doivent être verts.

## Lancer

```bash
python3 -m http.server 8000 --bind 127.0.0.1   # depuis la racine du dépôt
# puis http://127.0.0.1:8000/jeu/
```
- `jeu/index.html?bc=1` : le mode en ligne passe par BroadcastChannel. Deux onglets du même navigateur peuvent alors jouer l'un contre l'autre, sans réseau.
- Les polices sont locales (`polices/`, chemin `../polices/` depuis `jeu/`). Garder `polices/` à côté de `jeu/`.

## Architecture

Pas de compilation ni de dépendance npm. **Tout le jeu tient dans `jeu/index.html`** (environ 2 750 lignes) :
- **HTML** : `#start` (accueil, arbre de choix IA / ami → même appareil / en ligne → créer / rejoindre), `#game` (`#table`, `#side` avec `#chain` et `#insp`) et `#ov` (fenêtres : règles, galerie, compte rendu, passage d'appareil, verdict).
- **CSS** : plusieurs blocs `<style>` empilés par versions (V1 à V10, puis les couches graphiques de la reprise). Les blocs du bas l'emportent, souvent avec `!important`. Une consolidation reste à faire, mais elle doit être **iso-rendu** et faite avec l'accord de l'auteur.
- **JS**, un seul `<script>`, découpé en sections `/* ---------- X ---------- */` :
  - CASTES, CARTES (`CARDS` via `M()` pour les collaborateurs et `S()` pour les actions, effets codés) ;
  - MOTEUR : état `G`, `play`, `attack`, `deaths`, `startTurn`, `endTurnCore` ; chaque effet émet un événement avec `ev()` ;
  - IA, PARTIE (`newGame`, `passScreen`, `finish`), RENDU (`buildTable`, `render` avec réconciliation `sync`, `cardHTML`, `ribbonName`, `renderInsp`) ;
  - ANIMATIONS : `playEvents` rejoue les événements (comètes, éclats, chaîne numérotée) ;
  - SONS : WebAudio synthétisé, sans fichier ;
  - EN LIGNE : objet `NET`, avec l'hôte qui fait autorité. Transports dans l'ordre : `window.claude` room (sur claude.ai), BroadcastChannel (`?bc=1`), puis PeerJS (`peerjs.min.js` local, unpkg en secours). Sérialisation par `serFull`/`serSnap` ; la main adverse arrive en cartes fantômes (`ghostHand`).
  - INTERACTIONS, ÉCRAN DE DÉPART, galerie (`openCollection`), règles (`RULES`).
- Le moteur tourne aussi hors navigateur (`HEADLESS`). Le simulateur `outils/simulation.js` l'utilise.

Les données de référence (`donnees/cartes.json`, `castes.json`, `REGLES.md`) sont des **exports de la V10**. La source de vérité reste `jeu/index.html`. Si une carte change, régénérer ces exports.

## Anatomie d'une carte (positions en % du cadre 968×1468)

- illustration : left 11,9 %, top 15 %, largeur 76,2 %, hauteur 29,6 % ;
- nom : SVG `textPath` courbé selon la caste ;
- gemme ovale de rareté ; texte sur le parchemin ;
- coût : saphir poli à chiffres blancs ;
- attaque (épée) et résistance (bouclier) sur une même ligne de base ; le chiffre d'attaque est à 56 % de la largeur de son icône ;
- largeur pilotée par la variable `--cw`.

## Images

- `jeu/img/<id>.webp` : 89 illustrations en 840×560 (83 cartes + 6 chefs `H_<caste>`).
- `jeu/img/ui/` : 54 éléments d'interface (cadres par caste, gemmes, chiffres, médaillons, boutons, plateau, logo, dos).
- Les sources PNG en pleine résolution sont **hors dépôt**, à cause de leur poids (environ 300 Mo). Elles sont dans l'archive « GOTHA archive complete 2026-12-16.zip », dossier `sources-originales/`.

## Historique

- V1 à V10 : développement sur claude.ai.
- Reprise du 16 décembre 2026 : version graphique définitive, puis deux correctifs. D'abord, la fiche défile au lieu d'écraser le portrait à 320 px. Ensuite, la fiche d'un collaborateur éliminé se ferme.
- Publié comme artifact claude.ai « Gotha — jeu de cartes ». Pour cette publication, `../polices/` est réécrit en `polices/`, car l'artifact sert `index.html` à la racine.
- Correctif du 16 décembre 2026 : l'invité qui recharge sa page reprend la numérotation de ses actions après le dernier accusé de l'hôte. Sans cela, l'hôte les ignorait toutes.
- Publié sur GitHub Pages le 16 décembre 2026 : https://gotha-jeu.github.io/GOTHA/ (dépôt public `gotha-jeu/GOTHA`). Le workflow `.github/workflows/pages.yml` relance simulation et e2e à chaque push sur `main`, et ne publie que si les deux passent. Le site ne contient que `jeu/`, `polices/` et la redirection `index.html`.
- Refonte mobile du 17 décembre 2026, validée par l'auteur sur téléphone (bloc CSS `gotha-mobile-main`, fonctions `portraitPhone`, `fanHand`, `placePlateau`). En portrait sur téléphone seulement : main en éventail de cartes entières, collaborateurs dimensionnés selon leur nombre, plateau recalé pour que le cuir couvre les deux camps, bandeau d'effets masqué. Bureau et paysage inchangés.
- **Anonymat** : l'identité de l'auteur ne doit apparaître nulle part, ni dans les fichiers ni dans les commits. Ce dépôt signe ses commits « GOTHA <gotha@localhost> » (configuration locale).

## Chantiers en attente

1. Multijoueur sur **deux vrais appareils** : une partie en ligne via le site GitHub Pages (PeerJS) a fonctionné le 16 décembre 2026. Restent à éprouver : revanche, coupure réseau, et le salon claude.ai.
2. Si l'hôte recharge sa page, la partie est perdue, car l'état n'existe qu'en mémoire chez l'hôte. On pourrait le sauvegarder ou le confier à l'invité.
3. Raccourcir les noms de carte les plus longs, avec l'accord de l'auteur sur les nouveaux noms.
4. Web app installable (manifest, service worker, icônes) au nom de Gotha. L'hébergement public est fait (GitHub Pages).
5. Consolider les feuilles de style, sans changer le rendu.
