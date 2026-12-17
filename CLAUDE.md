# GOTHA — consignes pour Claude

Jeu de cartes satirique dans les coulisses du pouvoir, sur le modèle de Hearthstone. Sous-titre : « Pour monter, il faut bien marcher sur quelqu'un. » L'auteur du jeu décide en dernier ressort.

## Règles de travail

- **Toujours répondre en français.**
- **La direction artistique est définitive.** Elle a été réalisée avec ChatGPT et validée par l'auteur le 16 décembre 2026. Ne modifier ni couleurs, ni cadres, ni typographie, ni disposition, ni animations, ni images sans son accord explicite. Un bug de mise en page peut se corriger, à condition de garder le rendu visé, puis de le signaler.
- **Contenu** : tous les personnages sont des archétypes fictifs. Aucun nom ni aucune illustration ne doit évoquer une personne réelle identifiable, chefs de caste compris.
- Le message de commit dit le **pourquoi**. Une branche par chantier.
- Avant de livrer, lancer `node outils/simulation.js 300` (moteur), les tests de cartes `node outils/lot01.js`, `node outils/lot02.js`, `node outils/extension.js`, `node outils/decks.js` et `node outils/paquets.js`, puis `python3 tests/e2e.py` (interface, mobile, multijoueur). Tout doit être vert.

## Lancer

```bash
python3 -m http.server 8000 --bind 127.0.0.1   # depuis la racine du dépôt
# puis http://127.0.0.1:8000/jeu/
```
- `jeu/index.html?bc=1` : le mode en ligne passe par BroadcastChannel. Deux onglets du même navigateur peuvent alors jouer l'un contre l'autre, sans réseau.
- Les polices sont locales (`polices/`, chemin `../polices/` depuis `jeu/`). Garder `polices/` à côté de `jeu/`.

## Architecture

Pas de compilation ni de dépendance npm. **Tout le jeu tient dans `jeu/index.html`** (environ 2 900 lignes) :
- **HTML** : `#start` (accueil, arbre de choix IA / ami → même appareil / en ligne → créer / rejoindre), `#game` (`#table`, `#side` avec `#chain` et `#insp`) et `#ov` (fenêtres : règles, galerie, compte rendu, passage d'appareil, verdict).
- **CSS** : plusieurs blocs `<style>` empilés par versions (V1 à V10, puis les couches graphiques de la reprise). Les blocs du bas l'emportent, souvent avec `!important`. Une consolidation reste à faire, mais elle doit être **iso-rendu** et faite avec l'accord de l'auteur.
- **JS**, un seul `<script>`, découpé en sections `/* ---------- X ---------- */` :
  - CASTES, CARTES (`CARDS` via `M()` pour les collaborateurs et `S()` pour les actions, effets codés) ;
  - MOTEUR : état `G`, `play`, `attack`, `deaths`, `startTurn`, `endTurnCore` ; chaque effet émet un événement avec `ev()` ;
  - IA, PARTIE (`newGame`, `passScreen`, `finish`), RENDU (`buildTable`, `render` avec réconciliation `sync`, `cardHTML`, `ribbonName`, `renderInsp`) ;
  - ANIMATIONS : `playEvents` rejoue les événements (comètes, éclats, chaîne numérotée) ;
  - SONS : 20 événements jouent des bruitages enregistrés (`jeu/sons/*.m4a`, table `SMP_FILES`, `smpPlay`) ; les 6 autres (`turn`, `buff`, `kill`, `scandal`, `win`, `lose`) gardent leur synthèse WebAudio ;
  - EN LIGNE : objet `NET`, avec l'hôte qui fait autorité. Transports dans l'ordre : `window.claude` room (sur claude.ai), BroadcastChannel (`?bc=1`), puis PeerJS (`peerjs.min.js` local, unpkg en secours). Sérialisation par `serFull`/`serSnap` ; la main adverse arrive en cartes fantômes (`ghostHand`).
  - INTERACTIONS, ÉCRAN DE DÉPART, galerie (`openCollection`), règles (`RULES`).
- Le moteur tourne aussi hors navigateur (`HEADLESS`). Le simulateur `outils/simulation.js` l'utilise.

Les données de référence (`donnees/cartes.json`, `castes.json`, `REGLES.md`) sont des exports de la version à 150 cartes (17 décembre 2026). La source de vérité reste `jeu/index.html`. Si une carte change, régénérer ces exports.

## Anatomie d'une carte (positions en % du cadre 968×1468)

- illustration : left 11,9 %, top 15 %, largeur 76,2 %, hauteur 29,6 % ;
- nom : SVG `textPath` courbé selon la caste ;
- gemme ovale de rareté ; texte sur le parchemin ;
- coût : saphir poli à chiffres blancs ;
- attaque (épée) et résistance (bouclier) sur une même ligne de base ; le chiffre d'attaque est à 56 % de la largeur de son icône ;
- largeur pilotée par la variable `--cw`.

## Images

- `jeu/img/<id>.webp` : 161 illustrations en 840×560 (155 cartes et jetons + 6 chefs `H_<caste>`).
- `jeu/img/ui/` : 70 éléments d'interface (cadres par caste, gemmes, chiffres, médaillons, boutons, plateau, logo, dos, lauriers d'argent de la Crédibilité), dont `alliances/` : 15 emblèmes des cartes à double caste, nommés `<caste1>-<caste2>.webp` dans l'ordre des castes de la carte.
- Les sources PNG en pleine résolution sont **hors dépôt**, à cause de leur poids (environ 300 Mo). Elles sont dans l'archive « GOTHA archive complete 2026-12-16.zip », dossier `sources-originales/`.

## Historique

- V1 à V10 : développement sur claude.ai.
- Reprise du 16 décembre 2026 : version graphique définitive, puis deux correctifs. D'abord, la fiche défile au lieu d'écraser le portrait à 320 px. Ensuite, la fiche d'un collaborateur éliminé se ferme.
- Publié comme artifact claude.ai « Gotha — jeu de cartes ». Pour cette publication, `../polices/` est réécrit en `polices/`, car l'artifact sert `index.html` à la racine.
- Correctif du 16 décembre 2026 : l'invité qui recharge sa page reprend la numérotation de ses actions après le dernier accusé de l'hôte. Sans cela, l'hôte les ignorait toutes.
- Publié sur GitHub Pages le 16 décembre 2026 : https://gotha-jeu.github.io/GOTHA/ (dépôt public `gotha-jeu/GOTHA`). Le workflow `.github/workflows/pages.yml` relance simulation et e2e à chaque push sur `main`, et ne publie que si les deux passent. Le site ne contient que `jeu/`, `polices/` et la redirection `index.html`.
- Refonte mobile du 17 décembre 2026, validée par l'auteur sur téléphone (bloc CSS `gotha-mobile-main`, fonctions `portraitPhone`, `fanHand`, `placePlateau`). En portrait sur téléphone seulement : main en éventail de cartes entières, collaborateurs dimensionnés selon leur nombre, plateau recalé pour que le cuir couvre les deux camps, bandeau d'effets masqué. Bureau et paysage inchangés.
- Intégration du 17 décembre 2026 : travaux validés par l'auteur, réalisés avec ChatGPT à partir de la version artifact (archive « GOTHA-Claude.zip »). 72 cartes en six lots (150 cartes jouables et 5 jetons), decks de 40 cartes (mono-caste : 30 distinctes ; hybride : 40 distinctes, pouvoir de la première caste) renouvelés à chaque partie, pioche bonus tous les trois tours personnels (main de moins de dix cartes, deck non vide), fondu des cadres et emblèmes des cartes à double caste, plaques en cuir bordeaux sans dorure, lauriers d'argent de la Crédibilité. Fusion à trois voies sans conflit avec nos changements (reconnexion, refonte mobile). Outils de l'archive : `outils/lot01.js`, `lot02.js`, `extension.js` (cartes, decks, pioche) et `diversite.js` (comparatif des variantes de pioche, résultats dans `donnees/simulations.jsonl`). La galerie de revue `72-cartes.html` est restée hors du dépôt.
- Équilibrage du 17 décembre 2026 (proposé, à valider par l'auteur) : 21 cartes retouchées sur le coût, l'attaque ou la résistance, sans changer aucun texte. Mesure IA contre IA avec `node outils/equilibre.js 30` (toutes les paires de decks, deux sièges) : l'écart de victoires entre castes passe de 7 à 2,6 points, et de 17 à 4,5 points en mono-caste.
- Reprise après rechargement (17 décembre 2026) : en ligne, chaque onglet garde sa partie dans `sessionStorage` (`netSave`, `netSaved`, `netForget`). L'hôte y met l'état complet (`serHost`/`deHost`), sa numérotation et le dernier accusé ; au rechargement, il rouvre la même partie sous le même code (`netResumeHost`, avec nouvelles tentatives si PeerJS retient encore l'ancien identifiant), et l'invité se reconnecte seul. L'invité, lui, retrouve son code et ses castes sans rien ressaisir. Pas de « bye » envoyé au déchargement pendant une partie. Quitter (Accueil, Annuler) efface la sauvegarde.
- Même reprise pour une partie contre l'IA ou à deux sur le même appareil (`locSave`, `locSaved`, `locResume`, clé `gotha-partie-locale`) : sauvegarde après chaque action ; au rechargement, l'IA termine le tour en cours, et à deux l'écran de passage revient pour garder la main cachée. Suite e2e `reprise`.
- Mode Collection, phase 1 (17 décembre 2026, validée par l'auteur et publiée) : le jeu actuel reste le **mode libre**, sans compte. Un compte local facultatif (`localStorage`, clé `gotha-compte`, section `COLLECTION` du script) donne l'édition de base (78 cartes, `BASE_SET`) et six decks de départ de 32 cartes (`starterDeck`). Decks construits de 30 à 40 cartes, deux exemplaires au plus, un par légendaire (`deckCheck`, `deckCastes`) ; trois castes ou plus : **Gouvernement de coalition**, le pouvoir tourne à chaque tour personnel (`powerCaste`). Écrans : choix du deck à l'accueil, « Ma collection » (decks, cartes), éditeur de deck. Contre l'IA, celle-ci joue un deck de départ d'une caste au hasard (un deck construit dans les 150 cartes la rendait trop faible : 63 à 77 % de victoires pour le joueur). En ligne, l'hôte vérifie le deck de l'invité (message `refus`). Tests : `outils/decks.js`, suite e2e `collection`. Phases suivantes approuvées : paquets quotidiens, Fonds secrets et broyeuse, missions et exploits ; puis comptes en ligne ; puis carrière, édition or, album, législatures. Tout nouveau visuel passe par un prompt ChatGPT rédigé pour l'auteur.
- Mode Collection, phase 2 (17 décembre 2026, validée par l'auteur et publiée) : section `PROGRESSION` du script. Paquets gratuits seulement : un par jour, cumulable jusqu'à trois (`dailyTick`), plus un par exploit et par palier de défi. Cinq cartes tirées parmi les 72 des lots (`packPool`, hors édition de base) : 70 % communes, 22 % rares, 6 % épiques, 2 % légendaires, au moins une rare, légendaire garantie au 30e paquet sans légendaire. Les épiques et légendaires évitent d'abord les cartes déjà complètes. Les exemplaires en trop vont à la broyeuse et deviennent des Fonds secrets (dissolution 5/20/100/400, fabrication 40/100/400/1 600). L'édition de base ne se dissout pas. Trois missions du jour (dont une à relancer), onze exploits et quatre défis à paliers. Le suivi lit le flux d'événements (`trackRecs` dans `doAct` et `guestApply`, `trackEnd` dans `finish`), contre l'IA et en ligne, jamais à deux sur le même appareil. Chaque partie a un identifiant `gid` et ne compte qu'une fois, même après rechargement. Tests : `outils/paquets.js` (avec une simulation d'économie : un joueur très assidu complète les lots en 81 jours environ), suite e2e `collection`. Visuels provisoires : les dos de carte existants servent de paquet ; les prompts ChatGPT du paquet, de l'icône des Fonds secrets et de la bannière « Gérer ma collection » sont à demander à l'auteur.
- Bruitages Sonniss (17 décembre 2026, branche `sons`, à valider par l'auteur) : l'auteur a choisi 18 fichiers WAV dans les banques Sonniss pour 20 événements (tableau `GOTHA-Choix-Sonniss-final.xlsx`, qui fait foi, et `affectations.json`). Les originaux restent intacts dans `sons-sources/`, ignoré par git : la licence Sonniss interdit de redistribuer les fichiers bruts, et le dépôt est public. `outils/sons/monter.py` vérifie leurs empreintes, choisit le passage, coupe le silence, pose les fondus, harmonise les niveaux par catégorie (discret, ordinaire, spectaculaire) et encode en AAC (`jeu/sons/`, environ 230 Ko en tout, plus `sons.json`). Dans le jeu, `SMP_GAIN` aligne ces sons sur le niveau des sons synthétisés conservés. Un même son ne s'empile pas, six voix au plus. Les sons raccourcissent aux vitesses ×2 et ×4. Les impacts (dégâts, Recours, affaiblissement, gel, Démenti) partent à l'arrivée de l'orbe. Couper le son arrête aussi les sons en cours. Page d'écoute avant / après : `outils/sons/comparaison.html` (servir le dépôt, ne pas publier). Renvoi en main, broyeuse et déclenchement n'avaient aucun son auparavant.
- **Anonymat** : l'identité de l'auteur ne doit apparaître nulle part, ni dans les fichiers ni dans les commits. Ce dépôt signe ses commits « GOTHA <gotha@localhost> » (configuration locale).

## Chantiers en attente

1. Multijoueur sur **deux vrais appareils** : une partie en ligne via le site GitHub Pages (PeerJS) a fonctionné le 16 décembre 2026. Restent à éprouver : revanche, coupure réseau, et le salon claude.ai.
2. (fait) Reprise après rechargement, en ligne comme en local.
3. Raccourcir les noms de carte les plus longs, avec l'accord de l'auteur sur les nouveaux noms.
4. Web app installable (manifest, service worker, icônes) au nom de Gotha. L'hébergement public est fait (GitHub Pages).
5. Consolider les feuilles de style, sans changer le rendu.
