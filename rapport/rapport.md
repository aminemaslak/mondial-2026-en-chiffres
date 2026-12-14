# Quelle équipe a été la plus forte de la Coupe du monde 2026 ?

**Amine Maslak et Tom Haton** · Analyse de données, M2, Université Lyon 1

## En bref

- **Question :** l'équipe qui gagne la Coupe du monde est-elle celle qui est forte partout ?
- **Réponse :** non. L'Espagne a gagné en étant 25e sur 48 en physique. L'Allemagne, la plus complète, est sortie dès les 16es de finale.
- **Ce qui va le plus avec la victoire :** les tirs cadrés et les passes. La course, beaucoup moins.
- **Limite principale :** un seul tournoi. Nous décrivons ce Mondial, nous ne prouvons pas une règle.

L'application se lance avec `lancer.bat` (Windows) ou les commandes du `README.md`.

## 1. Notre question

Au départ, nous pensions que l'équipe qui gagne n'est pas forte dans un seul domaine, mais dans tous. Beaucoup d'équipes défendent bien ou courent vite sans gagner.

Pour le tester, nous séparons le **résultat** (victoires, tour atteint) et le **niveau** dans quatre domaines : attaque, défense, passes, physique. Si nous avons raison, l'Espagne, championne, doit être parmi les meilleures partout.

## 2. Les données

Elles viennent des rapports du FIFA Training Centre, mis en tables par Hesham El Alamy ([Alamyy/Worldcup26](https://github.com/Alamyy/Worldcup26), CC BY 4.0) : 104 matchs, 48 équipes, 1 039 joueurs ayant joué. Principales corrections :

| Problème trouvé | Correction |
|---|---|
| 26 joueurs ouzbeks classés au Ghana | Équipe corrigée pour ce match |
| 3 joueurs écrits de deux façons | Fusion par équipe et numéro de maillot |
| Prolongations non signalées | Déduites de la dernière action : 9 matchs |
| Vainqueur d'Australie - Égypte manquant | Égypte, car elle joue le tour suivant |

## 3. Nos choix de méthode

### Des statistiques que tout le monde comprend

Notre application s'adresse aussi à ceux qui ne suivent pas le football. Nous gardons douze statistiques, trois par domaine :

- **Attaque :** buts marqués, tirs, tirs cadrés
- **Défense :** buts encaissés, tirs concédés, pertes de balle provoquées
- **Passes :** possession, passes réussies, précision des passes
- **Physique :** distance parcourue, course rapide, vitesse maximale

Nous avons écarté les « buts attendus » (xG) : les passionnés les connaissent, mais ils sont difficiles à expliquer à un débutant.

### La moyenne par match, pas le total

Les équipes ont joué entre 3 et 8 matchs, et un total avantage celles qui vont loin. Les buts le montrent bien : l'Espagne en a marqué 14 et l'Allemagne 11, mais en deux fois plus de matchs. Par match, l'Allemagne est 1re à égalité avec les Pays-Bas (2,75) et l'Espagne 14e (1,75).

Ce choix a un défaut que nous acceptons : un match avec prolongation compte comme un match normal, alors qu'il dure 30 minutes de plus.

### Le rang plutôt que l'écart à la moyenne

Pour chaque statistique, nous classons les 48 équipes : la première a 100, la dernière 0. La note d'un domaine est la moyenne de ses trois statistiques.

Nous aurions pu utiliser l'écart à la moyenne (z-score), plus précis. Nous préférons le rang parce qu'il se comprend tout de suite : « 1re sur 48 » parle à tout le monde, « 1,7 écart-type au-dessus de la moyenne » non.

Son défaut est d'effacer la taille des écarts. En possession, l'Espagne (57,9 %) devance à peine la Turquie (57,7 %), et le rang ne dit pas que c'est si serré.

### Spearman plutôt que Pearson

Pour savoir quelles statistiques vont avec les victoires, nous gardons Spearman. Il compare des classements : il suffit que les deux montent ensemble, même sans former une droite. C'est aussi cohérent avec nos notes, fondées sur le rang.

La précision des passes montre l'intérêt de ce choix. Le Paraguay est un point isolé : 69 % de passes réussies, loin derrière l'avant-dernière équipe (76 %), mais 40 % de victoires. Ce seul point fait passer Pearson de 0,76 à 0,65. Spearman bouge moins : de 0,79 à 0,74.

### La PCA plutôt que t-SNE

Nous voulions voir toutes les équipes sur une seule image. Nous mettons les douze statistiques à la même échelle, puis nous les réduisons à deux dimensions.

Nous gardons la PCA parce que ses axes ont un sens qu'on peut expliquer à quelqu'un qui n'y connaît rien :

- **Vers la droite :** l'équipe a le ballon et tire souvent.
- **Vers le haut :** elle court beaucoup et fait perdre des ballons à l'adversaire.

Avec t-SNE, les axes ne veulent rien dire, et l'image dépend du réglage : les voisines de l'Espagne changent en partie selon la perplexité. En échange, la PCA perd de l'information : notre carte garde 63 % des différences entre équipes.

### K-means plutôt que DBSCAN

Nous voulons que chaque équipe ait un groupe, pour que chacun retrouve la sienne. K-means le garantit. DBSCAN, lui, écarte trop d'équipes, et aucun réglage essayé ne convient :

| Distance (eps) | Résultat de DBSCAN |
|---|---|
| 2,25 | 31 équipes sur 48 hors groupe |
| 2,5 | 22 hors groupe |
| 2,75 | 11 hors groupe, les 37 autres dans un seul groupe |

Le mélange gaussien donne presque le même résultat que k-means : seul le Japon change de groupe. Nous prenons deux groupes, car c'est là que la silhouette est la meilleure (0,28, contre 0,20 avec trois).

### Les duels, pour mesurer la surprise

La chance ne se mesure pas directement. Nous mesurons autre chose : **l'équipe meilleure que l'autre sur un point gagne-t-elle vraiment le match ?** Nous comptons sur les 84 matchs qui ont un vainqueur, sans ceux où les deux équipes sont à égalité sur ce point.

50 % veut dire pile ou face, mais dépasser 50 % ne suffit pas : le hasard peut donner 48 sur 84. D'après un test binomial au seuil de 5 %, il faut au moins 52 victoires sur 84, soit 62 %.

## 4. L'application

Elle guide le visiteur pour qu'il formule **sa propre hypothèse** :

1. **Tester une idée :** il choisit une idée (« l'équipe qui court le plus gagne »), devine, puis voit la réponse et un contre-exemple.
2. **Bonne partout ? :** quatre notes par équipe et une phrase de résumé.
3. **Qui se ressemble ? :** la carte et les trois équipes les plus proches de la sienne.

Les **Fiches** donnent le détail par équipe et par joueur. Les **Coulisses** sont destinées à l'évaluation : on y retrouve les méthodes des TP et leurs réglages.

| TP du cours | Dans les Coulisses |
|---|---|
| Exploration | Corrections, Pearson, Spearman, nuages de points |
| Réduction de dimension | PCA, t-SNE |
| Clustering | K-means, mélange gaussien, DBSCAN, silhouette |

Nous n'avons pas utilisé le TP sur les réseaux, ni node2vec.

## 5. Ce que les données racontent

**L'Espagne n'est pas bonne partout.** Elle est 1re en défense et en passes, 5e en attaque, mais 25e en physique.

**L'équipe la plus complète n'a pas gagné.** L'Allemagne a la meilleure moyenne (88, contre 84 pour l'Espagne) et sa plus mauvaise note est 80. Contre le Paraguay, elle a tiré 21 fois contre 7, mais le match a fini à 1-1 et elle a perdu aux tirs au but.

**Les tirs et les passes vont avec la victoire, la course beaucoup moins :**

| L'équipe qui... | gagne | Différent de pile ou face ? |
|---|---|---|
| cadre le plus de tirs | 85 % | oui |
| rate le moins ses passes | 80 % | oui |
| a le plus souvent le ballon | 76 % | oui |
| réussit le plus de passes | 75 % | oui |
| tire le plus | 72 % | oui |
| fait perdre le plus de ballons à l'autre | 60 % | non |
| court le plus | 57 % | non |
| court le plus à grande vitesse | 54 % | non |
| a le joueur le plus rapide | 54 % | non |

Les corrélations vont dans le même sens : 0,73 entre la note de passes et les victoires, 0,21 pour le physique.

**Deux familles d'équipes apparaissent.** Les 26 équipes qui dominent le jeu gagnent en moyenne 51 % de leurs matchs, les 22 qui le subissent 11 %. Les huit quarts de finalistes sont dans la première. La frontière reste floue, comme le montre la silhouette (0,28, loin de 1).

### Notre conclusion

Notre idée de départ n'est pas confirmée. L'équipe la plus complète est l'Allemagne, et elle n'a pas gagné : être fort partout n'est pas obligatoire pour être champion, et cela ne suffit pas non plus.

Nous pensons qu'il y a aussi une part de chance. L'équipe la plus précise dans ses passes perd quand même 20 % des matchs qui ont un vainqueur. Ces surprises peuvent venir de la chance, mais aussi de la tactique ou de la forme du jour. Dans un tournoi à élimination directe, une seule suffit pour sortir.

Nous pensons enfin que l'Espagne avait peut-être plus d'envie de gagner. C'est un avis, pas un résultat : aucune de nos statistiques ne mesure le mental.

## 6. Limites

- **Des adversaires différents.** L'Allemagne n'a joué que 4 matchs, dont un 7-1 contre Curaçao qui gonfle ses moyennes.
- **Le choix des statistiques physiques.** L'Espagne est 12e en distance, mais 44e en vitesse maximale. En retirant une des trois statistiques, elle va de la 13e à la 37e place en physique. L'Allemagne reste 1re au total dans tous les cas.
- **Des statistiques liées au résultat.** Les buts décident du score : leur lien avec les victoires est en partie évident.
- **Un lien n'est pas une cause.** Avoir le ballon peut aider à gagner, mais mener au score change aussi la façon de jouer.

## 7. Utilisation de l'IA

- **L'ensemble des choix méthodologiques** du projet (problématique, hypothèse, découpage en domaines, normalisation par match, calcul des notes, sélection des méthodes d'analyse et de visualisation, interprétation des résultats et limites) a été défini et arbitré par nos soins.

- Claude (Claude Code) a uniquement servi **d'appui technique ponctuel** pour accélérer l'écriture de certains scripts (nettoyage, composants d'interface Dash) et la mise en forme du rapport, sur la base de nos spécifications et après vérification complète de chaque sortie.
