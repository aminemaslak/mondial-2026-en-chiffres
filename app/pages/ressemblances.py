import dash
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

import analyses as a
import donnees as d
from composants import BLEU, ENCRE, ORANGE, champ, graphique, liste, placer_noms, suite

dash.register_page(__name__, name="3. Qui se ressemble ?", path="/ressemblances", order=2)

GROUPES = a.grouper("kmeans", 2)
CARTE = a.carte("pca")
STYLE = {1: ("Dominent le jeu", BLEU, "circle"), 2: ("Subissent le jeu", ORANGE, "diamond")}

layout = html.Div([
    html.H1("Quelles équipes jouent pareil ?"),
    html.P("Chaque point est une équipe. Plus deux points sont proches, plus leurs chiffres se ressemblent.", className="intro"),
    champ("Choisissez une équipe", liste("re-id", d.EQUIPES, "FRA")),
    html.Div(id="re-sortie"),
    suite("Voir le détail d'une équipe ou d'un joueur", "/fiches"),
])


@callback(Output("re-sortie", "children"), Input("re-id", "value"))
def afficher(e):
    proches = a.plus_proches(e)
    vus = [e] + proches
    noms = [d.EQUIPES[i] if i in vus or d.niveau(i) >= 4 else "" for i in CARTE.index]
    places = dict(zip(CARTE.index, placer_noms(CARTE["x"], CARTE["y"], noms, 820, 400)))
    noms = dict(zip(CARTE.index, noms))
    fig = go.Figure()
    for g, (nom, couleur, symbole) in STYLE.items():
        m = GROUPES[GROUPES == g].index
        fig.add_scatter(
            x=CARTE.loc[m, "x"], y=CARTE.loc[m, "y"], mode="markers+text", name=nom, text=[noms[i] for i in m],
            textposition=[places[i] for i in m], customdata=[[d.EQUIPES[i], d.parcours(i)] for i in m],
            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<extra></extra>",
            marker=dict(size=[18 if i == e else 12 for i in m], color=couleur, symbol=symbole, opacity=[1 if i in vus else 0.45 for i in m],
                        line=dict(width=[3 if i == e else 1 for i in m], color=[ENCRE if i == e else "white" for i in m])))
    fig.update_layout(showlegend=True)
    fig.update_xaxes(title="←  subit          a le ballon et tire souvent  →", showticklabels=False)
    fig.update_yaxes(title="court et presse beaucoup  →", showticklabels=False)
    g1, g2 = (a.victoires[GROUPES == g].mean() * 10 for g in (1, 2))
    return html.Div([
        html.P([html.B(f"{d.EQUIPES[e]} · les trois équipes les plus proches : "), ", ".join(d.EQUIPES[i] for i in proches) + "."], className="constat"),
        graphique(fig, 560),
        html.P(f"L'ordinateur a trouvé deux familles sans savoir jusqu'où chaque équipe est allée. Les équipes qui dominent le jeu gagnent "
               f"environ {g1:.0f} matchs sur 10, les autres {g2:.0f} sur 10."),
        html.P("La limite entre les deux est floue : une équipe au milieu de la carte a un peu des deux. "
               "Le résumé de 12 statistiques en une image perd aussi des détails.", className="note"),
    ])
