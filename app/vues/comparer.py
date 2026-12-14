import pandas as pd
from dash import Input, Output, callback, dcc, html

import donnees as d
from composants import SERIES, barres, champ, choix_calcul, graphique, tableau

FINALISTES = d.matchs.loc[d.matchs["phase"] == "Finale", ["domicile_id", "exterieur_id"]].iloc[0].tolist()

layout = html.Div([
    html.H2("Comparer des équipes"),
    html.P("Par défaut : les deux finalistes. Trois équipes maximum.", className="intro"),
    html.Div([
        champ("Équipes", dcc.Dropdown(id="co-ids", options=d.EQUIPES, value=FINALISTES, multi=True)),
        champ("Calcul", choix_calcul("co-mode", d.MODES)),
        champ("Graphique", dcc.Dropdown(id="co-stat", options=d.options(d.STATS_EQUIPE), value="buts_pour", clearable=False)),
    ], className="filtres"),
    html.Div(id="co-sortie"),
])


@callback(Output("co-sortie", "children"), Input("co-ids", "value"), Input("co-mode", "value"), Input("co-stat", "value"))
def afficher(equipes, mode, stat):
    if not equipes:
        return html.P("Choisissez au moins une équipe.")
    trop = len(equipes) > 3
    equipes = equipes[:3]
    t = d.bilan_equipes(mode).loc[equipes]
    fig = barres(t[stat], t["equipe"], SERIES[:len(t)], horizontal=True, text=[d.nombre(v) for v in t[stat]],
                 textposition="outside", cliponaxis=False, hovertemplate="<b>%{y}</b><br>%{x:.2f}<extra></extra>")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(range=[0, t[stat].max() * 1.12 or 1])
    lignes = [{"Statistique": nom} | {t.loc[e, "equipe"]: d.nombre(t.loc[e, c]) for e in equipes}
              for c, (nom, _) in d.STATS_EQUIPE.items()]
    return html.Div([
        html.P("Seules les trois premières équipes sont affichées.", className="constat") if trop else None,
        html.H2(d.STATS_EQUIPE[stat][0]), html.P(d.STATS_EQUIPE[stat][1]),
        graphique(fig, 90 + 60 * len(t)),
        html.H2("Toutes les statistiques"),
        html.P("Matchs joués : " + ", ".join(f"{r.equipe} {r.matchs}" for r in t.itertuples()) + "."),
        tableau(pd.DataFrame(lignes), lignes=len(lignes), tri=False),
    ])
