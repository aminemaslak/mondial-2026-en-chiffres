import dash
from dash import Input, Output, State, callback, dcc, html

import analyses as a
import donnees as d
from composants import BLEU, GRIS, barres, graphique, suite

dash.register_page(__name__, path="/", name="1. Tester une idée", order=0)

layout = html.Div([
    html.H1("Au foot, qu'est-ce qui fait gagner ?"),
    html.P("Vous avez sûrement une idée. Testez-la sur les matchs de la Coupe du monde 2026.", className="intro"),
    html.Div([
        html.Div([html.Span("1", className="pastille"), html.B("Choisissez votre idée")], className="etape"),
        html.Div(["Je pense que l'équipe qui…"], className="phrase"),
        dcc.Dropdown(id="id-choix", options=[{"label": t, "value": s} for s, t in a.IDEES.items()],
                     placeholder="Choisir", clearable=False, searchable=False),
        html.Div("… gagne le match.", className="phrase"),
        html.Div([html.Span("2", className="pastille"), html.B("Devinez : combien de fois sur 10\u00a0?")], className="etape"),
        dcc.Slider(id="id-pari", min=0, max=10, step=1, value=5, allow_direct_input=False,
                   marks={i: str(i) for i in range(11)}),
        html.P("0 : jamais · 5 : une fois sur deux, comme à pile ou face · 10 : toujours", className="note"),
        html.Button("Voir la réponse", id="id-bouton", className="bouton", n_clicks=0),
    ], className="jeu"),
    html.Div(id="id-reponse"),
])


def pari_compare(pari, part):
    ecart = pari - part * 10
    if abs(ecart) < 1:
        return "Bien vu !"
    return "C'est moins que ce que vous pensiez." if ecart > 0 else "C'est plus que ce que vous pensiez."


def verdict(r):
    if r["hasard"]:
        return "Votre idée ne se vérifie pas", "Le résultat est trop proche de pile ou face : ce point ne suffit pas à dire qui va gagner."
    return "Votre idée tient la route", "C'est nettement plus que pile ou face. Mais ça ne marche pas à tous les coups."


def exemple(stat, r):
    """Le match qui contredit le plus l'idée."""
    m = r["contraires"].nlargest(1, "ecart").iloc[0]
    fin = " aux tirs au but" if m["tirs_au_but"] else ""
    nom = d.STATS_EQUIPE[stat][0]
    return html.P([html.B("Le contre-exemple le plus fort : "),
                   f"{m['equipe']} - {m['equipe_perdant']} ({m['buts_pour']}-{m['buts_contre']}). Vainqueur{fin} : {m['equipe']}. "
                   f"{nom} : {d.nombre(m[stat])} contre {d.nombre(m[f'{stat}_perdant'])}."], className="constat")


@callback(Output("id-reponse", "children"), Input("id-bouton", "n_clicks"), State("id-choix", "value"), State("id-pari", "value"))
def repondre(clics, stat, pari):
    if not clics:
        return None
    if stat is None:
        return html.P("Choisissez d'abord une idée dans la liste.", className="constat")
    r = a.tester_idee(stat)
    titre, explication = verdict(r)
    non = r["total"] - r["oui"]
    t = a.bilan_idees
    fig = barres(t["part"].astype(float) * 100, ["… " + a.IDEES[s] for s in t.index], [BLEU if s == stat else GRIS for s in t.index], horizontal=True,
                 text=[f"{p * 100:.0f} %" for p in t["part"]], textposition="outside", cliponaxis=False,
                 hovertemplate="L'équipe qui %{y}<br>gagne dans %{x:.0f} % des matchs<extra></extra>")
    fig.add_vline(x=50, line=dict(color="#666666", width=1, dash="dash"), annotation_text="pile ou face", annotation_position="top")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(range=[0, 100], visible=False)
    return html.Div([
        html.Div([
            html.Div(f"L'équipe qui {a.IDEES[stat]} gagne", className="phrase"),
            html.Div(f"{r['part'] * 10:.0f} fois sur 10", className="resultat"),
            html.P(f"Vous aviez dit {pari} sur 10. {pari_compare(pari, r['part'])}"),
            html.H2(titre), html.P(explication),
            html.Div([html.Span(className="carre oui") for _ in range(r["oui"])] + [html.Span(className="carre non") for _ in range(non)],
                     className="carres", role="img", **{"aria-label": f"{r['oui']} matchs oui, {non} matchs non"}),
            html.P([html.Span(className="carre oui"), f" {r['oui']} matchs où elle a gagné   ",
                    html.Span(className="carre non"), f" {non} matchs où elle a perdu"], className="legende"),
            exemple(stat, r),
        ], className="reponse"),
        html.H2("Et les autres idées ?"),
        html.P("À quelle fréquence l'équipe qui… gagne-t-elle le match ?"),
        graphique(fig, 440, haut=34),
        html.P(f"Calculé sur les {len(a.duels)} matchs qui ont un vainqueur. Quand les deux équipes sont à égalité sur ce point, le match n'est pas compté.",
               className="note"),
        suite("Et l'Espagne, championne : est-elle bonne partout ?", "/bilan"),
    ])
