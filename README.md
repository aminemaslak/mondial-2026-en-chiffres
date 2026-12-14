# Mondial 2026 en chiffres

Application web pour explorer les statistiques de la Coupe du monde 2026, sans connaissances en analyse de données.

**Question :** quelle équipe a été la plus forte, statistiquement ? Faut-il être le meilleur dans un domaine pour gagner, ou être bon partout ?

Projet d'analyse de données (M2 TIW / Data Science, Lyon 1). Groupe : Amine Maslak et Tom Haton.

## Lancer l'application

Il faut Python 3.10 ou plus récent.

**Windows :** double-cliquer sur `lancer.bat`.

**Linux, macOS ou en ligne de commande :**
```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python app/app.py
```
Le navigateur s'ouvre tout seul ; sinon, aller sur http://127.0.0.1:8050. Les données sont incluses : après l'installation, aucune connexion n'est nécessaire.

## Contenu

```
app/app.py            lancement et menu
app/donnees.py        chargement des données et calculs
app/analyses.py       notes, corrélations, PCA, t-SNE, clustering
app/composants.py     graphiques, tableaux et tuiles
app/pages/            les cinq pages du menu
app/vues/             contenu des onglets « Fiches » et « Coulisses »
scripts/nettoyage.py  données brutes -> données nettoyées
data/raw/             fichiers d'origine, non modifiés
data/processed/       fichiers nettoyés, lus par l'application
rapport/rapport.md    rapport du projet
```

Pour refaire le nettoyage : `python scripts/nettoyage.py`

## Données

Rapports d'après-match du FIFA Training Centre, mis en tables par Hesham El Alamy :
[Alamyy/Worldcup26](https://github.com/Alamyy/Worldcup26) (CC BY 4.0), version `7cc05cd`.
Projet étudiant, non affilié à la FIFA.
