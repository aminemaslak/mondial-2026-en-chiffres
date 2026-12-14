import dash
from dash import html

from composants import onglets
from vues import classement, comparer, equipe, joueur

dash.register_page(__name__, name="Fiches", path="/fiches", order=3)

layout = html.Div([
    html.H1("Les fiches"),
    html.P("Cherchez votre équipe ou votre joueur préféré.", className="intro"),
    onglets("fi-onglets", ("Équipe", equipe.layout), ("Joueur", joueur.layout), ("Comparer", comparer.layout), ("Classement", classement.layout)),
])
