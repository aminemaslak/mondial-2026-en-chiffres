import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

import analyses as a
import donnees as d
from composants import BLEU, DIVERGENT, GRIS, barres, champ, graphique, liste, placer_noms

VARIABLES = {a.NOMS[s]: a.X[s] for s in a.STATS} | {f"Note · {c}": a.notes[c] for c in a.notes}
METHODES = [{"label": "Spearman : compare les classements", "value": "spearman"},
            {"label": "Pearson : cherche une ligne droite", "value": "pearson"}]

layout = html.Div([
    html.H2("Qu'est-ce qui va avec la victoire ?"),
    html.P("Une corrélation va de -1 à 1. Proche de 1 : les équipes qui en font beaucoup gagnent plus. "
           "Proche de 0 : aucun lien visible. Proche de -1 : elles gagnent moins.", className="intro"),
    champ("Mesure du lien", dcc.RadioItems(id="li-methode", options=METHODES, value="spearman", className="radios")),
    html.Div(id="li-barres"),
    html.H2("Regarder un lien de près"),
    champ("Statistique", liste("li-var", list(VARIABLES), a.NOMS["passes_pct"])),
    html.Div(id="li-nuage"),
    html.H2("Les liens entre toutes les statistiques"),
    html.Div(id="li-matrice"),
    html.P("Attention : un lien n'est pas une cause. Une équipe qui mène au score peut avoir plus facilement le ballon, par exemple.",
           className="constat"),
])


@callback(Output("li-barres", "children"), Output("li-matrice", "children"), Input("li-methode", "value"))
def afficher_liens(methode):
    c = a.correlations(methode)
    v = c["Victoires"].drop("Victoires").sort_values(ascending=False)
    fig = barres(v, v.index, BLEU, horizontal=True, text=[d.nombre(x) for x in v], textposition="outside", cliponaxis=False,
                 hovertemplate="<b>%{y}</b><br>corrélation avec les victoires : %{x:.2f}<extra></extra>")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(range=[-1, 1], zeroline=True, zerolinecolor="#999999")
    m = go.Figure(go.Heatmap(z=c, x=c.columns, y=c.index, colorscale=DIVERGENT, zmin=-1, zmax=1, xgap=2, ygap=2,
                             texttemplate="%{z:.1f}", hovertemplate="%{y}<br>%{x}<br>corrélation : %{z:.2f}<extra></extra>",
                             colorbar=dict(thickness=10, outlinewidth=0)))
    m.update_yaxes(autorange="reversed")
    m.update_xaxes(tickangle=-45)
    return html.Div([html.H2("Lien de chaque statistique avec les victoires par match"), graphique(fig, 460)]), graphique(m, 620)


@callback(Output("li-nuage", "children"), Input("li-var", "value"))
def afficher_nuage(nom):
    x = VARIABLES[nom]
    fig = go.Figure(go.Scatter(
        x=x, y=a.victoires, mode="markers", customdata=[[d.EQUIPES[e], d.parcours(e)] for e in x.index],
        marker=dict(size=11, color=[BLEU if e == d.CHAMPION else GRIS for e in x.index], line=dict(width=1, color="#7a808a")),
        hovertemplate="<b>%{customdata[0]}</b> · %{customdata[1]}<br>%{x:.2f}<br>%{y:.2f} victoire par match<extra></extra>"))
    demi = [e for e in x.index if d.niveau(e) >= 4]
    noms = [d.EQUIPES[e] if e in demi else "" for e in x.index]
    fig.update_traces(mode="markers+text", text=noms, textposition=placer_noms(x, a.victoires, noms, hauteur=360))
    fig.update_xaxes(title=nom)
    fig.update_yaxes(title="Victoires par match", range=[-0.08, 1.02])
    return html.Div([html.P("Un point = une équipe. La championne est en bleu, les demi-finalistes sont nommés."), graphique(fig, 440)])
