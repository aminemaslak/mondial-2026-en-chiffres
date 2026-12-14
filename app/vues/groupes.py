import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

import analyses as a
import donnees as d
from composants import CATEGORIES, GRIS, SEQUENTIEL, SYMBOLES, champ, graphique, placer_noms

layout = html.Div([
    html.H2("Quelles équipes se ressemblent ?"),
    html.P("L'ordinateur forme des groupes à partir des 12 statistiques, sans savoir jusqu'où chaque équipe est allée.", className="intro"),
    html.Div([
        champ("Méthode", dcc.RadioItems(id="gr-methode", value="kmeans", className="radios", options=[
            {"label": "K-means : groupes ronds, de taille proche", "value": "kmeans"},
            {"label": "Mélange gaussien : groupes de formes variées", "value": "gmm"},
            {"label": "DBSCAN : zones denses, le reste est hors groupe", "value": "dbscan"}])),
        html.Div(champ("Nombre de groupes", dcc.Slider(id="gr-k", min=2, max=8, step=1, value=2)), id="gr-regl-k"),
        html.Div(champ("Distance entre voisins (eps)", dcc.Slider(id="gr-eps", min=2, max=3, step=0.25, value=2.5)), id="gr-regl-eps"),
    ], className="filtres"),
    html.Div(id="gr-sortie"),
])


def nom_groupe(i):
    return f"Groupe {i}" if i else "Hors groupe"


def courbe(methode, k):
    s = a.SILHOUETTES[methode]
    fig = go.Figure(go.Scatter(x=s.index, y=s, mode="lines+markers", line=dict(width=2, color=CATEGORIES[0]),
                               marker=dict(size=[14 if i == k else 8 for i in s.index]),
                               hovertemplate="%{x} groupes<br>silhouette : %{y:.2f}<extra></extra>"))
    fig.update_xaxes(title="Nombre de groupes", dtick=1)
    fig.update_yaxes(title="Silhouette", range=[0, max(0.4, s.max() * 1.1)])
    return html.Div([
        html.H2("Combien de groupes choisir ?"),
        html.P("La silhouette mesure si les groupes sont bien séparés. 1 : très nets. 0 : mélangés."),
        graphique(fig, 300),
        html.P(f"Avec {k} groupes, elle vaut {d.nombre(s[k])}. Le meilleur score est {d.nombre(s.max())}, avec {s.idxmax()} groupes. "
               "Sous 0,5, les groupes se chevauchent : ce sont des tendances, pas des familles bien séparées.", className="constat"),
    ])


@callback(Output("gr-sortie", "children"), Output("gr-regl-k", "style"), Output("gr-regl-eps", "style"),
          Input("gr-methode", "value"), Input("gr-k", "value"), Input("gr-eps", "value"))
def afficher(methode, k, eps):
    g = a.grouper(methode, k, eps)
    xy = a.carte()
    places = pd.Series(placer_noms(xy["x"], xy["y"], [d.EQUIPES[e] for e in xy.index]), index=xy.index)
    presents = sorted(g.unique(), key=lambda i: (i == 0, i))
    fig = go.Figure()
    for i in presents:
        m = g[g == i].index
        fig.add_scatter(x=xy.loc[m, "x"], y=xy.loc[m, "y"], mode="markers+text", name=nom_groupe(i),
                        text=[d.EQUIPES[e] for e in m], textposition=list(places[m]), textfont_size=11,
                        customdata=[d.parcours(e) for e in m], hovertemplate="<b>%{text}</b> · %{customdata}<extra></extra>",
                        marker=dict(size=12, color=CATEGORIES[i - 1] if i else GRIS, symbol=SYMBOLES[i - 1] if i else "x",
                                    line=dict(width=1, color="white")))
    fig.update_layout(showlegend=True)
    fig.update_xaxes(title="Axe 1 de la carte")
    fig.update_yaxes(title="Axe 2 de la carte")

    colonnes = list(a.DOMAINES)
    profil = a.notes[colonnes].groupby(g).mean().loc[presents]
    h = go.Figure(go.Heatmap(z=profil, x=colonnes, y=[nom_groupe(i) for i in presents], colorscale=SEQUENTIEL, zmin=0, zmax=100,
                             texttemplate="%{z:.0f}", xgap=2, ygap=2, showscale=False,
                             hovertemplate="%{y}<br>%{x} : %{z:.0f} sur 100<extra></extra>"))
    h.update_yaxes(autorange="reversed")
    h.update_xaxes(side="top")
    membres = [html.Li([html.B(f"{nom_groupe(i)} ({(g == i).sum()} équipes, {d.nombre(a.victoires[g == i].mean())} victoire par match) : "),
                        ", ".join(sorted((d.EQUIPES[e] for e in g[g == i].index), key=list(d.EQUIPES.values()).index)) + "."]) for i in presents]
    visible, cache = {"flex": "1 1 260px"}, {"display": "none"}
    dbscan = methode == "dbscan"
    return html.Div([
        graphique(fig, 640),
        html.H2("Le profil de chaque groupe"), html.P("Note moyenne du groupe dans chaque domaine, de 0 à 100."),
        graphique(h, 70 + 44 * len(presents)),
        html.Ul(membres),
        None if dbscan else courbe(methode, k),
    ]), cache if dbscan else visible, visible if dbscan else cache
