from dash import Input, Output, callback, html

import donnees as d
from composants import barres, champ, graphique, liste, tuiles

BILAN = d.bilan_joueurs()
CHOIX = [{"label": f"{r.joueur} ({r.equipe})", "value": i} for i, r in BILAN.sort_values("joueur").iterrows()]

layout = html.Div([
    html.H2("Les chiffres d'un joueur"),
    html.Div([
        champ("Joueur (tapez un nom)", liste("jo-id", CHOIX, "ARG_lionel_messi")),
        champ("Statistique", liste("jo-stat", d.options(d.STATS_JOUEUR), "passes_reussies")),
    ], className="filtres"),
    html.Div(id="jo-sortie"),
])


@callback(Output("jo-sortie", "children"), Input("jo-id", "value"), Input("jo-stat", "value"))
def afficher(joueur, stat):
    b = BILAN.loc[joueur]
    nom, explication = d.STATS_JOUEUR[stat]
    m = d.joueurs_matchs[d.joueurs_matchs["joueur_id"] == joueur].merge(
        d.equipes_matchs[["match_id", "equipe_id", "numero", "adversaire", "phase"]], on=["match_id", "equipe_id"]).sort_values("numero")
    fig = barres(m["adversaire"], m[stat], customdata=m[["phase", "minutes"]],
                 hovertemplate="<b>%{x}</b> · %{customdata[0]}<br>%{y}<br>%{customdata[1]} minutes jouées<extra></extra>")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(rangemode="tozero", nticks=6)
    return html.Div([
        html.H2(f"{b['joueur']} · {b['poste']} · {b['equipe']}"),
        tuiles((b["matchs"], "matchs"), (b["minutes"], "minutes jouées"), (b["buts"], "buts"),
               (b["passes_reussies"], "passes réussies"), (d.nombre(b["vitesse_max_kmh"]), "km/h, vitesse max")),
        html.H2(f"{nom}, match par match"), html.P(explication), graphique(fig),
    ])
