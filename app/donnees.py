"""Chargement des données nettoyées et calculs communs à toutes les pages."""
from pathlib import Path

import pandas as pd

DOSSIER = Path(__file__).resolve().parent.parent / "data" / "processed"

matchs = pd.read_csv(DOSSIER / "matchs.csv", parse_dates=["date"])
equipes_matchs = pd.read_csv(DOSSIER / "equipes_matchs.csv", parse_dates=["date"])
joueurs_matchs = pd.read_csv(DOSSIER / "joueurs_matchs.csv")
passes = pd.read_csv(DOSSIER / "passes.csv")
journal = pd.read_csv(DOSSIER / "journal_nettoyage.csv")

equipes_matchs["minutes"] = equipes_matchs["prolongation"].map({True: 120, False: 90})
for resultat, colonne in [("Victoire", "victoires"), ("Nul", "nuls"), ("Défaite", "defaites")]:
    equipes_matchs[colonne] = (equipes_matchs["resultat"] == resultat).astype(int)

equipes_matchs["passes_pct"] = equipes_matchs["passes_reussies"] / equipes_matchs["passes"] * 100
equipes_matchs = equipes_matchs.merge(
    joueurs_matchs.groupby(["match_id", "equipe_id"], as_index=False)["vitesse_max_kmh"].max()
    .rename(columns={"vitesse_max_kmh": "vitesse_max"}), on=["match_id", "equipe_id"])

# colonne -> (nom affiché, explication pour un non-spécialiste)
STATS_EQUIPE = {
    "victoires": ("Victoires", "Matchs gagnés, tirs au but compris."),
    "buts_pour": ("Buts marqués", "Sans les tirs au but."),
    "tirs": ("Tirs", "Toutes les tentatives, cadrées ou non."),
    "tirs_cadres": ("Tirs cadrés", "Tirs qui allaient dans le but."),
    "buts_contre": ("Buts encaissés", "Moins il y en a, mieux c'est."),
    "tirs_contre": ("Tirs concédés", "Tirs de l'adversaire. Moins il y en a, mieux c'est."),
    "ballons_recuperes": ("Pertes de balle provoquées", "Ballons perdus par l'adversaire à cause de l'équipe."),
    "possession_pct": ("Possession (%)", "Part du temps avec le ballon. Le total ne fait pas 100 % : une partie est « disputée »."),
    "passes_reussies": ("Passes réussies", "Passes arrivées à un coéquipier."),
    "passes_pct": ("Précision des passes (%)", "Part des passes qui arrivent à un coéquipier."),
    "distance_km": ("Distance parcourue (km)", "Total de tous les joueurs de l'équipe."),
    "sprint_km": ("Course rapide (km)", "Distance courue entre 20 et 25 km/h."),
    "vitesse_max": ("Vitesse max (km/h)", "Pointe du joueur le plus rapide de l'équipe, en moyenne sur ses matchs."),
}
# Une moyenne n'a pas de « total du tournoi » : ces statistiques ne changent pas avec le calcul choisi
DEJA_MOYENNES = ["possession_pct", "passes_pct", "vitesse_max"]

STATS_JOUEUR = {
    "buts": ("Buts", "Sans les tirs au but."),
    "tirs": ("Tirs", "Toutes les tentatives."),
    "passes_reussies": ("Passes réussies", "Passes arrivées à un coéquipier."),
    "dribbles": ("Dribbles tentés", "Un contre un face à un adversaire."),
    "tacles_gagnes": ("Tacles gagnés", "Tacles qui ont permis de récupérer le ballon."),
    "interceptions": ("Interceptions", "Passes adverses coupées."),
    "ballons_recuperes": ("Ballons récupérés", "Ballons regagnés pour l'équipe."),
    "distance_km": ("Distance parcourue (km)", "Distance totale courue."),
    "sprints": ("Sprints", "Courses à plus de 20 km/h."),
    "vitesse_max_kmh": ("Vitesse max (km/h)", "Pointe de vitesse la plus haute du tournoi."),
}

# Trois façons de ramener des équipes à 3 matchs et à 8 matchs sur une même échelle
MODES = {"total": "Total du tournoi", "match": "Moyenne par match", "90": "Moyenne pour 90 minutes"}

CHAMPION = matchs.loc[matchs["phase"] == "Finale", "vainqueur_id"].iloc[0]
EQUIPES = equipes_matchs.drop_duplicates("equipe_id").set_index("equipe_id")["equipe"].sort_values(
    key=lambda s: s.str.normalize("NFD").str.encode("ascii", "ignore")).to_dict()      # tri sans tenir compte des accents
ORDRE_PHASES = ["Phase de groupes", "16es de finale", "8es de finale", "Quarts de finale", "Demi-finales",
                "Match pour la 3e place", "Finale"]


def options(stats):
    return [{"label": nom, "value": cle} for cle, (nom, _) in stats.items()]


def bilan_equipes(mode):
    """Une ligne par équipe. `mode` : total, match ou 90."""
    g = equipes_matchs.groupby("equipe_id")
    somme = g[list(STATS_EQUIPE)].sum()
    if mode == "match":
        somme = somme.div(g.size(), axis=0)
    elif mode == "90":
        somme = somme.div(g["minutes"].sum(), axis=0) * 90
    somme[DEJA_MOYENNES] = g[DEJA_MOYENNES].mean()
    somme["passes_pct"] = g["passes_reussies"].sum() / g["passes"].sum() * 100
    somme["matchs"] = g.size()
    somme["equipe"] = somme.index.map(EQUIPES)
    return somme


def bilan_joueurs():
    """Une ligne par joueur, totaux du tournoi."""
    g = joueurs_matchs.groupby("joueur_id")
    t = g[[c for c in STATS_JOUEUR if c != "vitesse_max_kmh"] + ["minutes"]].sum()
    t["vitesse_max_kmh"] = g["vitesse_max_kmh"].max()
    t["matchs"] = g.size()
    for c in ("joueur", "equipe", "equipe_id", "poste"):
        t[c] = g[c].first()
    return t


def parcours(equipe_id):
    """Dernier tour atteint par l'équipe."""
    if equipe_id == CHAMPION:
        return "Championne du monde"
    phases = equipes_matchs.loc[equipes_matchs["equipe_id"] == equipe_id, "phase"]
    return max(phases, key=ORDRE_PHASES.index)


def niveau(equipe_id):
    """Tour atteint en chiffre : 0 = groupes, 1 = 16es, 2 = 8es, 3 = quarts, 4 = demies, 5 = finale, 6 = titre."""
    if equipe_id == CHAMPION:
        return 6
    return {"Match pour la 3e place": 4, "Finale": 5}.get(parcours(equipe_id), ORDRE_PHASES.index(parcours(equipe_id)))


def nombre(x):
    """12.0 -> 12 ; 30.8 -> 30,8 ; 1.234 -> 1,23"""
    return f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")
