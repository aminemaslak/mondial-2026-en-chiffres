import dash
from dash import html

from composants import onglets
from vues import carte, donnees_vue, groupes, liens

dash.register_page(__name__, name="Coulisses", path="/coulisses", order=4)

layout = html.Div([
    html.H1("Les coulisses"),
    html.P("Pour les curieux : d'où viennent les chiffres, et les méthodes utilisées, avec leurs réglages.", className="intro"),
    onglets("cu-onglets", ("Données", donnees_vue.layout), ("Corrélations", liens.layout), ("Carte", carte.layout), ("Groupes", groupes.layout)),
])
