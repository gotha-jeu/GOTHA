# GOTHA

*Pour monter, il faut bien marcher sur quelqu'un.*

Jeu de cartes satirique dans les coulisses du pouvoir. Six castes (Politique, Ingénieur, Artiste, Affaires, Juriste, Médias) et des Neutres. Trois façons de jouer : contre l'IA, à deux sur le même appareil, ou en ligne avec un code de partie.

## Jouer en ligne

https://gotha-jeu.github.io/GOTHA/

## Jouer en local

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```
Ouvrir ensuite http://127.0.0.1:8000/jeu/

## Vérifier

```bash
node outils/simulation.js 300          # 300 parties IA contre IA : moteur et équilibrage
node outils/lot01.js && node outils/lot02.js && node outils/extension.js   # cartes, decks de 40, pioche bonus
node outils/decks.js                   # mode Collection : règles des decks, decks de départ, coalition
node outils/paquets.js                 # paquets, broyeuse, Fonds secrets, missions, exploits, économie
python3 -I outils/sons/monter.py sons-sources   # remonter les bruitages (macOS : afconvert), puis écouter outils/sons/comparaison.html
node outils/equilibre.js 30            # équilibre des castes, IA contre IA, toutes les paires de decks
pip install playwright && python3 -m playwright install chromium
python3 tests/e2e.py                   # solo (320 à 1 440 px), galerie et règles, même appareil, rechargement, collection, en ligne
```

## Organisation

| Dossier | Contenu |
|---|---|
| `jeu/` | le jeu : `index.html` (HTML + CSS + JS), images WebP, PeerJS |
| `polices/` | Barlow et Barlow Condensed (licence SIL OFL) |
| `donnees/` | exports de référence : cartes, castes, règles |
| `outils/` | simulateur IA, feuille des polices |
| `tests/` | tests de bout en bout Playwright |

Les consignes de développement (direction artistique définitive, architecture, chantiers en attente) sont dans `CLAUDE.md`.

Tous les personnages sont des archétypes fictifs. Toute ressemblance avec une personne réelle relèverait du pur génie satirique.
