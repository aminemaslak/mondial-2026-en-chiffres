from dash import Input, Output, callback, html

import donnees as d
from composants import BLEU, GRIS, barres, champ, choix_calcul, graphique, liste

layout = html.Div([
    html.H2("Classer les équipes"),
    html.P("Choisissez une statistique. La championne du monde est en bleu : est-elle toujours en tête ?", className="intro"),
    html.Div([
        champ("Statistique", liste("cl-stat", d.options(d.STATS_EQUIPE), "buts_pour")),
        champ("Calcul", choix_calcul("cl-mode", d.MODES)),
    ], className="filtres"),
    html.Div(id="cl-sortie"),
])


@callback(Output("cl-sortie", "children"), Input("cl-stat", "value"), Input("cl-mode", "value"))
def afficher(stat, mode):
    nom, explication = d.STATS_EQUIPE[stat]
    t = d.bilan_equipes(mode).sort_values(stat, ascending=False)
    rang = int(t[stat].rank(ascending=False, method="min")[d.CHAMPION])
    fig = barres(t[stat], t["equipe"], [BLEU if e == d.CHAMPION else GRIS for e in t.index], horizontal=True,
                 customdata=t["matchs"], hovertemplate="<b>%{y}</b><br>%{x:.2f}<br>%{customdata} matchs<extra></extra>")
    fig.update_yaxes(autorange="reversed", showgrid=False, dtick=1)
    fig.update_xaxes(side="top", rangemode="tozero")
    unite = "Moyenne par match" if stat in d.DEJA_MOYENNES else d.MODES[mode]
    return html.Div([
        html.H2(f"{nom} · {unite.lower()}"),
        html.P(explication),
        html.P(f"{d.EQUIPES[d.CHAMPION]} : {d.nombre(t.loc[d.CHAMPION, stat])} ("
               f"{rang}{'re' if rang == 1 else 'e'} valeur la plus haute sur 48).", className="constat"),
        graphique(fig, 1080),
    ])
