# Règles de séance

Deux camps, 30 points de **Crédibilité** chacun. Le premier à 0 est grillé. Chaque tour, vous piochez une carte et gagnez 1 **Influence** de plus (jusqu'à 10), que vous dépensez pour jouer vos cartes. Aux tours personnels 3, 6, 9 et suivants par multiples de trois, vous piochez une carte supplémentaire si votre main contient moins de dix cartes après la pioche normale et si la pioche contient encore une carte. Le second joueur reçoit une carte de plus et un **Café du matin** (+1 Influence).

Les **collaborateurs** restent sur la table (7 maximum) et peuvent attaquer à partir du tour suivant : un collaborateur adverse (les deux s'infligent leurs dégâts) ou directement la Crédibilité adverse. Les **actions** font leur effet puis disparaissent. Votre **pouvoir** de caste coûte 2 Influence, une fois par tour.

Touchez une carte puis touchez-la à nouveau (ou « Jouer ») ; touchez un collaborateur prêt (halo vert) puis sa cible. Chaque effet est numéroté : le panneau « Résolution » et les pastilles sur le plateau montrent dans quel ordre il s'applique.

## Lire une carte

- Influence : ce que coûte la carte.
- Attaque : les dégâts infligés.
- Résistance : les dégâts encaissés avant de quitter ses fonctions.

## Mots-clés

- **Garde rapprochée** : Les ennemis doivent l'attaquer en priorité.
- **Urgence** : Peut attaquer dès son arrivée.
- **Recours** : Le premier dégât subi est annulé.
- **Frénésie** : Attaque deux fois par tour.
- **Entrée** : Effet déclenché quand la carte est jouée depuis la main.
- **Pot de départ** : Effet déclenché quand le collaborateur quitte ses fonctions.
- **Gelé** : Ne peut pas attaquer à son prochain tour.
- **Immunité** : Absorbe les dégâts avant la Crédibilité.
- **Rachat** : Prenez le contrôle d'un collaborateur adverse.

## Mécaniques de caste

- **Majorité (Politique)** : Bonus si vous avez plus de collaborateurs que l'adversaire.
- **Itération (Ingénieur)** : +1/+1 chaque fois que vous jouez une autre carte Ingénieur.
- **Inspiration (Artiste)** : Se déclenche quand vous jouez une carte d'une autre caste (neutres comprises).
- **Buzz (Médias)** : Effet renforcé si un Scandale a eu lieu ce tour.
- **Mono-caste** : Certaines figures légendaires ont un bonus si votre deck n'a qu'une caste (hors neutres).
- **Pont** : Cartes réservées aux decks hybrides, qui comptent pour les deux castes.

## Glossaire affiché dans la fiche des cartes

- **Garde rapprochée** : Les ennemis doivent l’attaquer en priorité.
- **Urgence** : Peut attaquer dès son arrivée.
- **Recours** : Le premier dégât subi est annulé.
- **Frénésie** : Attaque deux fois par tour.
- **Entrée** : Se déclenche quand la carte est jouée depuis la main.
- **Pot de départ** : Se déclenche quand le collaborateur quitte ses fonctions.
- **Fin de ton tour** : Se déclenche à la fin de chacun de vos tours.
- **Début de ton tour** : Se déclenche au début de chacun de vos tours.
- **Itération** : +1/+1 chaque fois que vous jouez une autre carte Ingénieur.
- **Inspiration** : Se déclenche quand vous jouez une carte d’une autre caste (neutres comprises).
- **Majorité** : Bonus si vous avez plus de collaborateurs que l’adversaire.
- **Scandale** : Active le Buzz pour le reste du tour.
- **Buzz** : Effet renforcé si un Scandale a eu lieu ce tour.
- **Rachat** : Vous prenez le contrôle du collaborateur adverse.
- **Immunité** : Absorbe les dégâts avant la Crédibilité.
- **Gel** : Le collaborateur gelé ne peut pas attaquer à son prochain tour.
- **Censure** : Le collaborateur visé est détruit.
- **Mono-caste** : Bonus si votre deck ne contient qu’une seule caste (hors neutres).
- **Pont** : Carte réservée aux decks hybrides.

## Mise en place (rappel du moteur)

- Deck de 40 cartes construit automatiquement à partir d'une caste (deck pur) ou de deux castes (deck hybride, qui débloque les cartes « pont »). Les neutres complètent tous les decks.
- Pouvoir de caste : celui de la caste principale (la première choisie).
- Les données exactes de chaque carte sont dans `cartes.json` ; celles des castes dans `castes.json`.

## Composition renouvelée à chaque séance

- En mono-caste, les 18 cartes de la caste sont présentes. Dix cartes non légendaires sont doublées. Douze neutres distinctes complètent le deck. Le deck contient donc 30 titres différents.
- En hybride, chaque caste apporte 12 cartes ordinaires et 2 légendaires. Les deux ponts génériques et toutes les cartes du duo sont inclus. Huit ou neuf neutres complètent les 40 titres différents.
- Les cartes coûtant au maximum deux points d’Influence sont prioritaires pour les trois premières sélections de chaque caste, dans la limite des disponibilités. Le deck est ensuite mélangé.
- Les jetons et le Café du matin ne font pas partie des 40 cartes.
