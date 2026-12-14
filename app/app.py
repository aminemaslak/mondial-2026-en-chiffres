"""Point d'entrée : python app/app.py, puis http://127.0.0.1:8050"""
from threading import Timer
import webbrowser

import dash
from dash import Dash, Input, Output, callback, dcc, html

app = Dash(__name__, use_pages=True, title="Mondial 2026 en chiffres")
server = app.server      # utile pour un hébergement en ligne

PAGES = sorted(dash.page_registry.values(), key=lambda p: p["order"])

app.layout = html.Div([
    html.Header([
        html.Div("Mondial 2026 en chiffres", className="marque"),
        html.Nav(id="menu"),
    ]),
    html.Main(dash.page_container),
    html.Footer("Source : rapports d'après-match du FIFA Training Centre, "
                "mis en tables par Hesham El Alamy (Alamyy/Worldcup26, CC BY 4.0). Projet étudiant, non affilié à la FIFA."),
])


@callback(Output("menu", "children"), Input("_pages_location", "pathname"))
def menu(chemin):
    """Met en gras la page ouverte."""
    return [dcc.Link(p["name"], href=p["relative_path"], className="actif" if p["relative_path"] == chemin else "") for p in PAGES]


if __name__ == "__main__":
    Timer(1.5, webbrowser.open, ["http://127.0.0.1:8050"]).start()      # ouvre le navigateur une fois le serveur prêt
    app.run(debug=False)
