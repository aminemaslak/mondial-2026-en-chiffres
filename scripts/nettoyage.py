"""Nettoyage des données de la Coupe du monde 2026.

Lit    data/raw/coupe_du_monde_2026/*.csv  (fichiers d'origine, jamais modifiés)
Écrit  data/processed/*.csv                (fichiers utilisés par l'application)
       data/processed/journal_nettoyage.csv (trace de chaque correction)

Lancement :  python scripts/nettoyage.py
"""
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
BRUT = RACINE / "data" / "raw" / "coupe_du_monde_2026"
PROPRE = RACINE / "data" / "processed"

# Le rapport du match 47 (Portugal - Ouzbékistan) est codé « GHA » dans la source.
MATCH_MAL_CODE = "2026-M047-POR-GHA"

PHASES = {
    "Round of 32": "16es de finale",
    "Round of 16": "8es de finale",
    "Quarter-final": "Quarts de finale",
    "Semi-final": "Demi-finales",
    "Bronze final": "Match pour la 3e place",
    "Final": "Finale",
}

NOMS_FR = {
    "ALG": "Algérie", "ARG": "Argentine", "AUS": "Australie", "AUT": "Autriche", "BEL": "Belgique",
    "BIH": "Bosnie-Herzégovine", "BRA": "Brésil", "CAN": "Canada", "CIV": "Côte d'Ivoire", "COD": "RD Congo",
    "COL": "Colombie", "CPV": "Cap-Vert", "CRO": "Croatie", "CUW": "Curaçao", "CZE": "Tchéquie",
    "ECU": "Équateur", "EGY": "Égypte", "ENG": "Angleterre", "ESP": "Espagne", "FRA": "France",
    "GER": "Allemagne", "GHA": "Ghana", "HAI": "Haïti", "IRN": "Iran", "IRQ": "Irak", "JOR": "Jordanie",
    "JPN": "Japon", "KOR": "Corée du Sud", "KSA": "Arabie saoudite", "MAR": "Maroc", "MEX": "Mexique",
    "NED": "Pays-Bas", "NOR": "Norvège", "NZL": "Nouvelle-Zélande", "PAN": "Panama", "PAR": "Paraguay",
    "POR": "Portugal", "QAT": "Qatar", "RSA": "Afrique du Sud", "SCO": "Écosse", "SEN": "Sénégal",
    "SUI": "Suisse", "SWE": "Suède", "TUN": "Tunisie", "TUR": "Turquie", "URU": "Uruguay",
    "USA": "États-Unis", "UZB": "Ouzbékistan",
}

journal = []


def noter(probleme, correction, lignes):
    journal.append({"probleme": probleme, "correction": correction, "lignes_concernees": lignes})
    print(f"- {probleme} -> {correction} ({lignes})")


def lire(nom):
    return pd.read_csv(BRUT / f"{nom}.csv")


def corriger_code_equipe(df):
    """Remplace GHA par UZB, uniquement dans le match mal codé."""
    if "team_id" not in df or "match_id" not in df:
        return df
    lignes = (df["match_id"] == MATCH_MAL_CODE) & (df["team_id"] == "GHA")
    df.loc[lignes, "team_id"] = "UZB"
    for col in [c for c in df.columns if c.endswith("player_id")]:
        df.loc[lignes, col] = df.loc[lignes, col].str.replace("GHA_", "UZB_", regex=False)
    return df


def joueurs_en_double(apparitions):
    """Même équipe + même numéro = même joueur : on garde l'identifiant le plus fréquent."""
    correspondance = {}
    for _, g in apparitions.groupby(["team_id", "shirt_number"]):
        freq = g["player_id"].value_counts()
        for autre in freq.index[1:]:
            correspondance[autre] = freq.index[0]
    return correspondance


def preparer_matchs():
    m = lire("matches")
    # « ﬁ » est un seul caractère (ligature issue du PDF) : on le remplace par « fi »
    m["group"] = m["group"].str.replace("ﬁ", "fi")
    m["phase"] = m["group"].map(PHASES).fillna("Phase de groupes")
    m["groupe"] = m["group"].where(m["group"].str.startswith("Group")).str.replace("Group ", "")
    m["date"] = pd.to_datetime(m["date"], format="%d %B %Y")

    erreur = m["match_id"] == MATCH_MAL_CODE
    m.loc[erreur, "away_team_id"] = "UZB"

    # Prolongation : absente de la source, déduite de la dernière action enregistrée.
    # Les matchs normaux s'arrêtent avant 103', les autres vont au moins jusqu'à 111'.
    derniere = pd.concat([lire("player_events"), lire("attempts_at_goal")]).groupby("match_id")["minute"].max()
    m["prolongation"] = m["match_id"].map(derniere) >= 106
    noter("La durée du match n'est pas indiquée",
          "Colonne « prolongation » déduite de la minute de la dernière action",
          f"{m['prolongation'].sum()} matchs")

    # Vainqueur, tirs au but compris
    m["vainqueur_id"] = None
    m.loc[m["home_score"] > m["away_score"], "vainqueur_id"] = m["home_team_id"]
    m.loc[m["home_score"] < m["away_score"], "vainqueur_id"] = m["away_team_id"]
    m["tirs_au_but"] = (m["home_score"] == m["away_score"]) & (m["phase"] != "Phase de groupes")
    for i in m.index[m["tirs_au_but"]]:
        r = m.loc[i]
        if pd.notna(r["penalty_result"]):
            domicile = r["penalty_result"].startswith(r["home_team"])
            m.loc[i, "vainqueur_id"] = r["home_team_id"] if domicile else r["away_team_id"]
        else:
            # Résultat manquant : le vainqueur est l'équipe qui joue un match suivant
            suite = m[m["match_number"] > r["match_number"]]
            encore = set(suite["home_team_id"]) | set(suite["away_team_id"])
            qualifie = [e for e in (r["home_team_id"], r["away_team_id"]) if e in encore]
            assert len(qualifie) == 1, r["match_id"]
            m.loc[i, "vainqueur_id"] = qualifie[0]
            noter(f"Vainqueur aux tirs au but manquant ({NOMS_FR[r['home_team_id']]} - {NOMS_FR[r['away_team_id']]})",
                  f"Déduit du tour suivant : {NOMS_FR[qualifie[0]]}", "1 match")

    m["home_team"] = m["home_team_id"].map(NOMS_FR)
    m["away_team"] = m["away_team_id"].map(NOMS_FR)
    return m.rename(columns={
        "match_number": "numero", "home_team_id": "domicile_id", "away_team_id": "exterieur_id",
        "home_team": "domicile", "away_team": "exterieur", "home_score": "buts_domicile",
        "away_score": "buts_exterieur", "venue": "stade", "source_url": "source"
    })[["match_id", "numero", "date", "phase", "groupe", "stade", "domicile_id", "domicile",
        "buts_domicile", "buts_exterieur", "exterieur", "exterieur_id", "prolongation",
        "tirs_au_but", "vainqueur_id", "source"]]


def preparer_equipes_matchs(matchs):
    """Une ligne par équipe et par match (208 lignes)."""
    cles = corriger_code_equipe(lire("team_key_stats"))
    cles = cles[cles["team_id"] != "CONTEST"]          # part de possession « disputée »
    large = cles.pivot(index=["match_id", "team_id"], columns="metric", values="value")

    def nombre(col):
        return pd.to_numeric(large[col])

    def couple(col):
        """« 16 (4) » -> 16 et 4"""
        return large[col].str.extract(r"(\d+)\s*\((\d+)\)").astype(int)

    tirs, pressions, passes = (couple(c) for c in (
        "Attempts at Goal (On Target)",
        "Defensive Pressures Applied (Direct Pressures)",
        "Total Passes (Complete)"))
    t = pd.DataFrame({
        "tirs": tirs[0], "tirs_cadres": tirs[1],
        "xg": nombre("xG (Expected Goals)"),
        "possession_pct": nombre("Possession"),
        "passes": passes[0], "passes_reussies": passes[1],
        "progressions": nombre("Ball Progressions"),
        "lignes_cassees": nombre("Completed Line Breaks"),
        "centres": nombre("Crosses"),
        "receptions_dernier_tiers": nombre("Receptions in the Final Third"),
        "pressions": pressions[0], "pressions_directes": pressions[1],
        "ballons_recuperes": nombre("Forced Turnovers"),
        "seconds_ballons": nombre("Second Balls"),
        "distance_km": nombre("Total Distance Covered"),
        "sprint_km": nombre("Zone 4 - Low Speed Sprinting: 20-25 km/h"),
    }).reset_index().rename(columns={"team_id": "equipe_id"})
    noter("Deux nombres dans la même cellule, ex. « 16 (4) »", "Séparés en deux colonnes", "4 statistiques")

    d = matchs.rename(columns={"domicile_id": "equipe_id", "domicile": "equipe", "exterieur_id": "adversaire_id",
                               "exterieur": "adversaire", "buts_domicile": "buts_pour", "buts_exterieur": "buts_contre"})
    e = matchs.rename(columns={"exterieur_id": "equipe_id", "exterieur": "equipe", "domicile_id": "adversaire_id",
                               "domicile": "adversaire", "buts_exterieur": "buts_pour", "buts_domicile": "buts_contre"})
    colonnes = ["match_id", "numero", "date", "phase", "prolongation", "tirs_au_but", "equipe_id", "equipe",
                "adversaire_id", "adversaire", "buts_pour", "buts_contre", "vainqueur_id"]
    base = pd.concat([d[colonnes], e[colonnes]])
    base["resultat"] = "Nul"
    base.loc[base["vainqueur_id"] == base["equipe_id"], "resultat"] = "Victoire"
    base.loc[base["vainqueur_id"] == base["adversaire_id"], "resultat"] = "Défaite"

    r = base.drop(columns="vainqueur_id").merge(t, on=["match_id", "equipe_id"], validate="one_to_one")
    contre = r[["match_id", "equipe_id", "xg", "tirs"]].rename(
        columns={"equipe_id": "adversaire_id", "xg": "xg_contre", "tirs": "tirs_contre"})
    r = r.merge(contre, on=["match_id", "adversaire_id"], validate="one_to_one")
    return r.sort_values(["numero", "equipe"])


def preparer_joueurs_matchs(matchs, equipes, doubles):
    """Une ligne par joueur et par match réellement joué (3 288 lignes)."""
    a = corriger_code_equipe(lire("match_appearances"))
    a = a[a["appeared"]].copy()
    a["player_id"] = a["player_id"].replace(doubles)

    # Minutes jouées, sans le temps additionnel
    fin = a["match_id"].map(matchs.set_index("match_id")["prolongation"]).map({True: 120, False: 90})
    entree = a["subbed_on_minutes"].fillna(0)
    sortie = a[["subbed_off_minutes", "red_card_minutes"]].min(axis=1).fillna(fin)
    a["minutes"] = (sortie.clip(upper=fin) - entree.clip(upper=fin)).clip(lower=1).astype(int)

    balle = lire("player_in_possession_distributions")[[
        "appearance_id", "goals", "attempts_at_goal", "passes_attempted", "passes_completed",
        "ball_progressions", "line_breaks_completed", "take_ons", "crosses_attempted"]]
    defense = lire("player_out_of_possession")[[
        "appearance_id", "tackles_made_won", "interceptions", "blocks", "clearances",
        "possession_regains", "pressing_direct", "duels_won_aerial", "duels_won_physical"]]
    tacles = defense["tackles_made_won"].str.extract(r"(\d+) / (\d+)").astype(int)     # « 3 / 1 » : tentés / gagnés
    defense["tacles"], defense["tacles_gagnes"] = tacles[0], tacles[1]
    defense = defense.drop(columns="tackles_made_won")
    physique = lire("player_physical_data")[[
        "appearance_id", "total_distance_m", "sprints_zone4_5", "top_speed_kmh"]]
    j = a[["appearance_id", "match_id", "team_id", "player_id", "shirt_number", "position", "is_starter", "minutes"]]
    for t in (balle, defense, physique):
        j = j.merge(t, on="appearance_id", validate="one_to_one")

    # Un seul nom et un seul poste par joueur
    noms = lire("players").set_index("player_id")["display_name"].str.replace("ﬁ", "fi")
    j["joueur"] = j["player_id"].map(noms)
    j["position"] = j.groupby("player_id")["position"].transform(lambda s: s.mode()[0])
    j["position"] = j["position"].map({"GK": "Gardien", "DF": "Défenseur", "MF": "Milieu", "FW": "Attaquant"})
    j["total_distance_m"] = (j["total_distance_m"] / 1000).round(3)
    j["equipe"] = j["team_id"].map(equipes)
    return j.drop(columns="appearance_id").rename(columns={
        "team_id": "equipe_id", "player_id": "joueur_id", "shirt_number": "numero_maillot",
        "position": "poste", "is_starter": "titulaire", "goals": "buts", "attempts_at_goal": "tirs",
        "passes_attempted": "passes", "passes_completed": "passes_reussies",
        "ball_progressions": "progressions", "line_breaks_completed": "lignes_cassees",
        "take_ons": "dribbles", "crosses_attempted": "centres",
        "blocks": "contres", "clearances": "degagements", "possession_regains": "ballons_recuperes",
        "pressing_direct": "pressions_directes", "duels_won_aerial": "duels_aeriens",
        "duels_won_physical": "duels_physiques", "total_distance_m": "distance_km",
        "sprints_zone4_5": "sprints", "top_speed_kmh": "vitesse_max_kmh"})


def preparer_passes(doubles):
    p = corriger_code_equipe(lire("passing_network_edges"))
    vides = (p["pass_count"] == 0).sum()
    p = p[p["pass_count"] > 0].copy()
    noter("Le réseau liste aussi les couples de joueurs sans aucune passe", "Lignes à 0 retirées", f"{vides} lignes")
    for c in ("from_player_id", "to_player_id"):
        p[c] = p[c].replace(doubles)
    return p.rename(columns={"team_id": "equipe_id", "from_player_id": "passeur_id",
                             "to_player_id": "receveur_id", "pass_count": "passes"})[
        ["match_id", "equipe_id", "passeur_id", "receveur_id", "passes"]]


def main():
    PROPRE.mkdir(parents=True, exist_ok=True)

    apparitions = lire("match_appearances")
    faux_ghaneens = ((apparitions["match_id"] == MATCH_MAL_CODE) & (apparitions["team_id"] == "GHA")).sum()
    noter("Joueurs ouzbeks classés au Ghana (Portugal - Ouzbékistan)", "Équipe corrigée en UZB", f"{faux_ghaneens} joueurs")
    doubles = joueurs_en_double(corriger_code_equipe(apparitions))
    noter("Même joueur écrit de deux façons", "Fusion par équipe + numéro de maillot : " + ", ".join(
        f"{k} = {v}" for k, v in doubles.items()), f"{len(doubles)} joueurs")

    matchs = preparer_matchs()
    equipes = pd.concat([matchs[["domicile_id", "domicile"]].set_axis(["id", "nom"], axis=1),
                         matchs[["exterieur_id", "exterieur"]].set_axis(["id", "nom"], axis=1)]
                        ).drop_duplicates().set_index("id")["nom"]
    equipes_matchs = preparer_equipes_matchs(matchs)
    joueurs_matchs = preparer_joueurs_matchs(matchs, equipes, doubles)
    passes = preparer_passes(doubles)

    # Contrôles : le script s'arrête si quelque chose ne colle pas
    assert equipes.notna().all()
    assert len(equipes) == 48 and len(matchs) == 104 and len(equipes_matchs) == 208
    assert (joueurs_matchs.groupby("equipe_id")["joueur_id"].nunique() <= 26).all()
    textes = {"match_id", "equipe_id", "equipe", "joueur_id", "joueur", "poste"}
    assert all(pd.api.types.is_numeric_dtype(joueurs_matchs[c]) for c in set(joueurs_matchs) - textes)
    assert not joueurs_matchs.duplicated(["match_id", "joueur_id"]).any()
    assert not equipes_matchs.isna().any().any() and not joueurs_matchs.isna().any().any()
    assert (equipes_matchs["passes_reussies"] <= equipes_matchs["passes"]).all()
    assert (equipes_matchs["tirs_cadres"] <= equipes_matchs["tirs"]).all()
    assert set(passes["passeur_id"]) <= set(joueurs_matchs["joueur_id"])

    matchs.to_csv(PROPRE / "matchs.csv", index=False)
    equipes_matchs.to_csv(PROPRE / "equipes_matchs.csv", index=False)
    joueurs_matchs.to_csv(PROPRE / "joueurs_matchs.csv", index=False)
    passes.to_csv(PROPRE / "passes.csv", index=False)
    pd.DataFrame(journal).to_csv(PROPRE / "journal_nettoyage.csv", index=False)
    print(f"\nOK : {len(matchs)} matchs, {len(equipes)} équipes, "
          f"{joueurs_matchs['joueur_id'].nunique()} joueurs, {len(passes)} liens de passe")


if __name__ == "__main__":
    main()
