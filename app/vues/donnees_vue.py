import pandas as pd
from dash import html

import donnees as d
from composants import tableau

lexique = pd.DataFrame([{"Statistique": n, "Ce que ça veut dire": e} for n, e in d.STATS_EQUIPE.values()])

layout = html.Div([
    html.H2("D'où viennent les chiffres ?"),
    html.P(["Les données viennent des rapports d'après-match publiés par le FIFA Training Centre, mis en tables par ",
            html.A("Alamyy/Worldcup26", href="https://github.com/Alamyy/Worldcup26", target="_blank"),
            " sous licence CC BY 4.0."], className="intro"),
    html.H2("Corrections apportées"),
    tableau(d.journal, {"probleme": "Problème trouvé", "correction": "Correction", "lignes_concernees": "Concerne"}, tri=False),
    html.H2("Limites"),
    html.Ul([
        html.Li("Les équipes ont joué entre 3 et 8 matchs, contre des adversaires de niveaux différents."),
        html.Li("Neuf matchs sont allés en prolongation : les totaux par match y sont plus élevés."),
        html.Li("Les minutes jouées ne comptent pas le temps additionnel."),
        html.Li("Le réseau de passes contient environ 3 % de passes de moins que le tableau des joueurs."),
        html.Li("Les données ne donnent pas la position des actions sur le terrain."),
    ]),
    html.H2("Lexique"),
    tableau(lexique, lignes=len(lexique), tri=False),
])
