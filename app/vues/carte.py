import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

import analyses as a
import donnees as d
from composants import SEQUENTIEL_POINTS, barres, champ, graphique, liste, placer_noms

COULEURS = ["Tour atteint"] + list(a.DOMAINES) + ["Moyenne"]
TOURS = ["Groupes", "16es", "8es", "Quarts", "Demies", "Finale", "Titre"]

layout = html.Div([
    html.H2("Douze statistiques sur une seule carte"),
    html.P("Deux équipes proches sur la carte ont des chiffres qui se ressemblent.", className="intro"),
    html.Div([
        champ("Méthode", dcc.RadioItems(id="ca-methode", value="pca", className="radios", options=[
            {"label": "PCA : garde les grandes différences", "value": "pca"},
            {"label": "t-SNE : garde les voisins proches", "value": "tsne"}])),
        champ("Couleur des points", liste("ca-couleur", COULEURS, "Tour atteint")),
        html.Div(champ("Perplexité (nombre de voisins regardés)", dcc.Slider(
            id="ca-perp", min=5, max=30, step=None, marks={5: "5", 10: "10", 20: "20", 30: "30"}, value=10)), id="ca-reglage"),
    ], className="filtres"),
    html.Div(id="ca-sortie"),
])


@callback(Output("ca-sortie", "children"), Output("ca-reglage", "style"),
          Input("ca-methode", "value"), Input("ca-couleur", "value"), Input("ca-perp", "value"))
def afficher(methode, couleur, perplexite):
    xy = a.carte(methode, perplexite)
    par_tour = couleur == "Tour atteint"
    valeurs = [d.niveau(e) for e in xy.index] if par_tour else a.notes[couleur]
    echelle = dict(thickness=10, outlinewidth=0, title=None)
    if par_tour:
        echelle |= dict(tickvals=list(range(7)), ticktext=TOURS)
    fig = go.Figure(go.Scatter(
        x=xy["x"], y=xy["y"], mode="markers+text", text=[d.EQUIPES[e] for e in xy.index], textposition=placer_noms(xy["x"], xy["y"], [d.EQUIPES[e] for e in xy.index]), textfont_size=11,
        customdata=[[d.parcours(e)] + [f"{a.notes.loc[e, c]:.0f}" for c in a.DOMAINES] for e in xy.index],
        hovertemplate="<b>%{text}</b> · %{customdata[0]}<br>Attaque %{customdata[1]} · Défense %{customdata[2]}"
                      "<br>Passes %{customdata[3]} · Physique %{customdata[4]}<extra></extra>",
        marker=dict(size=12, color=valeurs, colorscale=SEQUENTIEL_POINTS, cmin=0, cmax=6 if par_tour else 100,
                    line=dict(width=1, color="white"), colorbar=echelle)))
    if methode == "tsne":
        fig.update_xaxes(showticklabels=False)
        fig.update_yaxes(showticklabels=False)
        return html.Div([graphique(fig, 640), html.P(
            "Avec t-SNE, seuls les voisinages comptent : les axes n'ont pas de sens et les grandes distances ne sont pas fiables.",
            className="constat")]), {"flex": "1 1 260px"}

    v1, v2 = a.variance * 100
    fig.update_xaxes(title=f"Axe 1 ({v1:.0f} % des différences)")
    fig.update_yaxes(title=f"Axe 2 ({v2:.0f} % des différences)")
    detail = []
    for axe in ("Axe 1", "Axe 2"):
        p = a.poids[axe].sort_values()
        b = barres(p, p.index, horizontal=True, hovertemplate="<b>%{y}</b><br>poids : %{x:.2f}<extra></extra>")
        b.update_xaxes(range=[-0.65, 0.65], zeroline=True, zerolinecolor="#999999")
        b.update_yaxes(showgrid=False)
        detail.append(html.Div([html.H3(f"Ce que mesure l'{axe.lower()}"), graphique(b, 380)]))
    return html.Div([
        graphique(fig, 640),
        html.P(f"Cette image garde {v1 + v2:.0f} % des différences entre les équipes ; le reste n'est pas visible ici.", className="constat"),
        html.P("Les barres montrent le poids de chaque statistique. À droite de zéro, elle pousse l'équipe vers la droite (axe 1) "
               "ou vers le haut (axe 2). À gauche, dans l'autre sens."),
        html.Div(detail, className="deux"),
    ]), {"display": "none"}
