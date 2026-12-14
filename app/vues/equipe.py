from dash import Input, Output, callback, html

import donnees as d
from composants import barres, champ, graphique, liste, tableau, tuiles

layout = html.Div([
    html.H2("Le parcours d'une équipe"),
    html.Div([
        champ("Équipe", liste("eq-id", d.EQUIPES, d.CHAMPION)),
        champ("Statistique", liste("eq-stat", d.options(d.STATS_EQUIPE), "buts_pour")),
    ], className="filtres"),
    html.Div(id="eq-sortie"),
])


@callback(Output("eq-sortie", "children"), Input("eq-id", "value"), Input("eq-stat", "value"))
def afficher(equipe, stat):
    m = d.equipes_matchs[d.equipes_matchs["equipe_id"] == equipe].sort_values("numero").copy()
    nom, explication = d.STATS_EQUIPE[stat]
    m["score"] = m["buts_pour"].astype(str) + " - " + m["buts_contre"].astype(str)
    m["note"] = m["tirs_au_but"].map({True: "tirs au but", False: ""}).where(
        m["tirs_au_but"], m["prolongation"].map({True: "après prolongation", False: ""}))
    m["jour"] = m["date"].dt.strftime("%d/%m")
    fig = barres(m["adversaire"], m[stat], customdata=m[["phase", "score", "resultat"]],
                 hovertemplate="<b>%{x}</b> · %{customdata[0]}<br>%{y:.4~g}<br>%{customdata[2]} %{customdata[1]}<extra></extra>")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(rangemode="tozero", nticks=6)

    j = d.bilan_joueurs()
    j = j[j["equipe_id"] == equipe].sort_values("minutes", ascending=False)
    return html.Div([
        tuiles((d.parcours(equipe), "meilleur tour atteint"), (len(m), "matchs"),
               (f"{m['victoires'].sum()} / {m['nuls'].sum()} / {m['defaites'].sum()}", "victoires / nuls / défaites"),
               (f"{m['buts_pour'].sum()} - {m['buts_contre'].sum()}", "buts marqués - encaissés")),
        html.H2(f"{nom}, match par match"), html.P(explication), graphique(fig),
        html.H2("Résultats"),
        tableau(m[["jour", "phase", "adversaire", "score", "resultat", "note"]],
                {"jour": "Date", "phase": "Tour", "adversaire": "Adversaire", "score": "Score", "resultat": "Résultat", "note": ""}, tri=False),
        html.H2("Joueurs"),
        tableau(j[["joueur", "poste", "matchs", "minutes", "buts", "passes_reussies", "tacles_gagnes"]],
                {"joueur": "Joueur", "poste": "Poste", "matchs": "Matchs", "minutes": "Minutes", "buts": "Buts",
                 "passes_reussies": "Passes réussies", "tacles_gagnes": "Tacles gagnés"}, lignes=26),
    ])
