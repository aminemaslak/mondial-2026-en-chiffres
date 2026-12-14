"""Les analyses du projet. Une ligne = une équipe, 12 statistiques en moyenne par match."""
import pandas as pd
from scipy.spatial.distance import cdist
from scipy.stats import binomtest
from sklearn.cluster import DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.metrics import silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

import donnees as d

GRAINE = 0      # même résultat à chaque lancement

DOMAINES = {
    "Attaque": ["buts_pour", "tirs", "tirs_cadres"],
    "Défense": ["buts_contre", "tirs_contre", "ballons_recuperes"],
    "Passes": ["possession_pct", "passes_reussies", "passes_pct"],
    "Physique": ["distance_km", "sprint_km", "vitesse_max"],
}
A_INVERSER = ["buts_contre", "tirs_contre"]      # moins il y en a, mieux c'est
STATS = [s for stats in DOMAINES.values() for s in stats]
NOMS = {s: d.STATS_EQUIPE[s][0] for s in STATS}

par_match = d.bilan_equipes("match")
X = par_match[STATS]
# Centrer-réduire : sinon les passes (des centaines) écrasent les buts (un ou deux)
X_norme = StandardScaler().fit_transform(X)


# --- 1. Notes par domaine -------------------------------------------------------------------------
def notes_par_domaine():
    """Note de 0 (dernière équipe) à 100 (première) pour chaque statistique, puis moyenne par domaine."""
    sens = X.copy()
    sens[A_INVERSER] *= -1
    note = (sens.rank() - 1) / (len(sens) - 1) * 100
    t = pd.DataFrame({domaine: note[stats].mean(axis=1) for domaine, stats in DOMAINES.items()})
    t["Moyenne"] = t[list(DOMAINES)].mean(axis=1)
    t["Point faible"] = t[list(DOMAINES)].min(axis=1)
    t["Point fort"] = t[list(DOMAINES)].max(axis=1)
    return t


notes = notes_par_domaine()
rangs = notes.rank(ascending=False, method="min").astype(int)


# --- 2. Corrélations (TP exploration) -------------------------------------------------------------
tableau_liens = pd.concat([par_match["victoires"].rename("Victoires"), X.rename(columns=NOMS)], axis=1)
victoires = par_match["victoires"]


def correlations(methode):
    """methode : pearson (lien en ligne droite) ou spearman (lien entre les rangs)."""
    return tableau_liens.corr(method=methode)


# --- 3. Réduction de dimension --------------------------------------------------------------------
_pca = PCA(n_components=2, random_state=GRAINE).fit(X_norme)
variance = _pca.explained_variance_ratio_
poids = pd.DataFrame(_pca.components_.T, index=[NOMS[s] for s in STATS], columns=["Axe 1", "Axe 2"])


def carte(methode="pca", perplexite=10):
    if methode == "pca":
        xy = _pca.transform(X_norme)
    else:
        xy = TSNE(n_components=2, perplexity=perplexite, init="pca", random_state=GRAINE).fit_transform(X_norme)
    return pd.DataFrame(xy, columns=["x", "y"], index=X.index)


# --- 4. Clustering --------------------------------------------------------------------------------
def grouper(methode="kmeans", k=2, eps=2.5):
    """Numéro de groupe de chaque équipe, de 1 à k (0 = hors groupe, DBSCAN seulement)."""
    if methode == "kmeans":
        g = KMeans(n_clusters=k, n_init=20, random_state=GRAINE).fit_predict(X_norme)
    elif methode == "gmm":
        # « diag » : 48 équipes, c'est trop peu pour estimer des covariances complètes sur 12 variables
        g = GaussianMixture(n_components=k, covariance_type="diag", n_init=5, random_state=GRAINE).fit_predict(X_norme)
    else:
        g = DBSCAN(eps=eps, min_samples=4).fit_predict(X_norme)
    g = pd.Series(g, index=X.index)
    # Groupe 1 = celui dont la note moyenne est la plus haute, pour une numérotation stable
    ordre = notes["Moyenne"].groupby(g[g >= 0]).mean().sort_values(ascending=False).index
    return g.map({ancien: i + 1 for i, ancien in enumerate(ordre)} | {-1: 0})


def silhouettes(methode, k_max=8):
    """Qualité du découpage pour chaque nombre de groupes (1 = groupes très nets, 0 = groupes mélangés)."""
    return pd.Series({k: silhouette_score(X_norme, grouper(methode, k)) for k in range(2, k_max + 1)})


SILHOUETTES = {m: silhouettes(m) for m in ("kmeans", "gmm")}


# --- 5. Les duels : l'équipe meilleure sur un point gagne-t-elle le match ? -------------------------
# Les buts n'y sont pas : celui qui en marque le plus gagne, par définition.
IDEES = {
    "passes_pct": "rate le moins ses passes",
    "passes_reussies": "réussit le plus de passes",
    "possession_pct": "a le plus souvent le ballon",
    "tirs": "tire le plus",
    "tirs_cadres": "cadre le plus de tirs",
    "ballons_recuperes": "fait perdre le plus de ballons à l'autre",
    "distance_km": "court le plus",
    "sprint_km": "court le plus à grande vitesse",
    "vitesse_max": "a le joueur le plus rapide",
}


def _duels():
    """Une ligne par match ayant un vainqueur (tirs au but compris) : l'équipe gagnante et l'équipe perdante."""
    e = d.equipes_matchs
    return e[e["resultat"] == "Victoire"].merge(
        e, left_on=["match_id", "adversaire_id"], right_on=["match_id", "equipe_id"], suffixes=("", "_perdant"))


duels = _duels()


def tester_idee(stat):
    """Compte les matchs où l'équipe devant sur `stat` a gagné. Les égalités sur la statistique sont retirées."""
    ecart = duels[stat] - duels[f"{stat}_perdant"]
    oui, total = int((ecart > 0).sum()), int((ecart != 0).sum())
    # Le hasard (pile ou face, 50 %) suffirait-il à expliquer ce résultat ? Seuil habituel de 5 %.
    hasard = binomtest(oui, total).pvalue >= 0.05
    return {"oui": oui, "total": total, "part": oui / total, "hasard": hasard,
            "contraires": duels[ecart < 0].assign(ecart=-ecart[ecart < 0])}


bilan_idees = pd.DataFrame({s: {c: v for c, v in tester_idee(s).items() if c != "contraires"} for s in IDEES}).T.sort_values("part", ascending=False)


# --- 6. Équipes les plus proches ------------------------------------------------------------------
_distances = pd.DataFrame(cdist(X_norme, X_norme), index=X.index, columns=X.index)


def plus_proches(equipe_id, n=3):
    """Les n équipes dont les 12 statistiques ressemblent le plus à celles de l'équipe."""
    return _distances[equipe_id].drop(equipe_id).nsmallest(n).index.tolist()
