"""Éléments d'affichage réutilisés par les pages."""
import plotly.graph_objects as go
from dash import dash_table, dcc, html

BLEU, ORANGE, VERT, GRIS = "#257de0", "#f47230", "#00b894", "#c9ced6"
SERIES = [BLEU, ORANGE, VERT]      # toujours dans cet ordre ; lisible par les daltoniens jusqu'à 3 séries
CATEGORIES = [BLEU, ORANGE, VERT, "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SYMBOLES = ["circle", "diamond", "square", "triangle-up", "star", "pentagon", "cross", "triangle-down"]      # en plus de la couleur
SEQUENTIEL = ["#f2f7fe", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]      # du plus faible au plus fort
SEQUENTIEL_POINTS = SEQUENTIEL[2:]      # sans les teintes trop claires pour un petit point
DIVERGENT = [[0, "#dc3c3d"], [0.5, "#efefef"], [1, "#257de0"]]
ENCRE, ENCRE_2, GRILLE = "#191919", "#666666", "#ececec"


def tuile(valeur, libelle):
    return html.Div([html.Div(valeur, className="valeur"), html.Div(libelle, className="libelle")], className="tuile")


def tuiles(*paires):
    return html.Div([tuile(v, l) for v, l in paires], className="tuiles")


def champ(libelle, composant):
    return html.Div([html.Label(libelle), composant], className="champ")


def choix_calcul(id, modes):
    return dcc.RadioItems(id=id, options=[{"label": nom, "value": cle} for cle, nom in modes.items()],
                          value="match", className="radios")


def liste(id, options, value, **kw):
    return dcc.Dropdown(id=id, options=options, value=value, clearable=False, **kw)


def graphique(fig, hauteur=380, haut=10):
    fig.update_layout(
        height=hauteur, margin=dict(l=10, r=20, t=haut, b=10), paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=13, color=ENCRE), separators=", ",
        bargap=0.3, hoverlabel=dict(bgcolor="white", font_color=ENCRE),
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, title=None))
    fig.update_xaxes(gridcolor=GRILLE, zeroline=False, automargin=True, title_font_color=ENCRE_2)
    fig.update_yaxes(gridcolor=GRILLE, zeroline=False, automargin=True, title_font_color=ENCRE_2)
    return dcc.Graph(figure=fig, config={"displayModeBar": False})


def placer_noms(x, y, noms, largeur=900, hauteur=560):
    """Choisit pour chaque nom la place (dessus, dessous, droite, gauche) qui chevauche le moins les autres."""
    px = (x - x.min()) / (x.max() - x.min()) * largeur
    py = (y - y.min()) / (y.max() - y.min()) * hauteur
    occupe = [(a - 7, b - 7, a + 7, b + 7) for a, b in zip(px, py)]      # les points eux-mêmes
    places = []
    for a, b, nom in zip(px, py, noms):
        l = len(nom) * 6
        essais = {"top center": (a - l / 2, b + 8, a + l / 2, b + 21), "bottom center": (a - l / 2, b - 21, a + l / 2, b - 8),
                  "middle right": (a + 9, b - 7, a + 9 + l, b + 7), "middle left": (a - 9 - l, b - 7, a - 9, b + 7)}

        def genes(c):
            return sum(c[0] < o[2] and o[0] < c[2] and c[1] < o[3] and o[1] < c[3] for o in occupe)

        choix = min(essais, key=lambda p: genes(essais[p]))
        occupe.append(essais[choix])
        places.append(choix)
    return places


def barres(x, y, couleur=BLEU, horizontal=False, **kw):
    fig = go.Figure(go.Bar(x=x, y=y, orientation="h" if horizontal else "v", marker_color=couleur, **kw))
    fig.update_layout(barcornerradius=4)
    return fig


def tableau(df, noms=None, lignes=15, tri=True):
    noms = noms or {}
    return dash_table.DataTable(
        data=df.to_dict("records"), columns=[{"name": noms.get(c, c), "id": c} for c in df.columns],
        page_size=lignes, sort_action="native" if tri else "none",
        style_table={"overflowX": "auto"}, style_as_list_view=True,
        style_header={"fontWeight": "600", "backgroundColor": "#f6f7f9", "border": "none"},
        style_cell={"fontFamily": "Inter, Segoe UI, Arial, sans-serif", "fontSize": 14, "padding": "8px 12px",
                    "textAlign": "left", "whiteSpace": "normal", "height": "auto"})


def suite(texte, lien):
    """Gros bouton en bas de page qui mène à l'étape suivante."""
    return html.Div(dcc.Link(f"{texte} →", href=lien, className="bouton"), className="suite")


def onglets(id, *vues):
    return dcc.Tabs(id=id, value=vues[0][0], className="onglets", children=[
        dcc.Tab(label=nom, value=nom, children=html.Div(contenu, className="onglet")) for nom, contenu in vues])
