import dash
import plotly.graph_objects as go
from dash import Input, Output, callback, html

import analyses as a
import donnees as d
from composants import BLEU, GRIS, SEQUENTIEL, barres, champ, graphique, liste, suite

dash.register_page(__name__, name="2. Bonne partout ?", path="/bilan", order=1)

COLONNES = list(a.DOMAINES) + ["Moyenne"]


def grille():
    t = a.notes.sort_values("Moyenne", ascending=False)
    fig = go.Figure(go.Heatmap(z=t[COLONNES], x=COLONNES, y=[d.EQUIPES[e] for e in t.index], colorscale=SEQUENTIEL, zmin=0, zmax=100,
                               texttemplate="%{z:.0f}", xgap=2, ygap=2, showscale=False,
                               hovertemplate="<b>%{y}</b><br>%{x} : %{z:.0f} sur 100<extra></extra>"))
    fig.update_yaxes(autorange="reversed", dtick=1)
    fig.update_xaxes(side="top")
    return graphique(fig, 1200)


layout = html.Div([
    html.H1("Pour être champion, faut-il être bon partout ?"),
    html.P("Chaque équipe reçoit quatre notes sur 100. 100 : la meilleure des 48 équipes. 50 : au milieu.", className="intro"),
    champ("Choisissez une équipe", liste("bi-id", d.EQUIPES, d.CHAMPION)),
    html.Div(id="bi-sortie"),
    html.H2("Les dix équipes les plus complètes"),
    html.P("Moyenne des quatre notes. À droite : jusqu'où l'équipe est allée."),
    html.Div(id="bi-top"),
    html.Details([html.Summary("Voir les notes des 48 équipes"), grille()]),
    html.Details([html.Summary("Comment les notes sont calculées"),
                  html.P("Pour chaque statistique, on classe les 48 équipes : la première a 100, la dernière 0. "
                         "Chaque note est la moyenne de trois statistiques, en moyenne par match :"),
                  html.Ul([html.Li(f"{domaine} : " + ", ".join(a.NOMS[s].lower() for s in stats) + ".") for domaine, stats in a.DOMAINES.items()])]),
    suite("Quelles équipes se ressemblent ?", "/ressemblances"),
])


def enumerer(mots):
    return mots[0] if len(mots) == 1 else ", ".join(mots[:-1]) + " et " + mots[-1]


def resume(e):
    """Décrit l'équipe en une phrase simple."""
    n = a.notes.loc[e, list(a.DOMAINES)]
    forts = [c.lower() for c in n.index if n[c] >= 75]
    faibles = [c.lower() for c in n.index if n[c] < 55]
    if not faibles:
        fin = "aucun domaine sous 55 : c'est une équipe complète." if forts else "un niveau correct dans tous les domaines."
        return (f"Très bien notée en {enumerer(forts)}, " if forts else "Pas de grand point fort, mais ") + fin
    if not forts:
        return f"Pas de grand point fort. Dans la moyenne ou en dessous en {enumerer(faibles)}."
    return f"Très bien notée en {enumerer(forts)}, mais dans la moyenne ou en dessous en {enumerer(faibles)}."


@callback(Output("bi-sortie", "children"), Output("bi-top", "children"), Input("bi-id", "value"))
def afficher(e):
    n = a.notes.loc[e, list(a.DOMAINES)]
    rang = a.rangs.loc[e]
    fig = barres(n, n.index, BLEU, horizontal=True, textposition="outside", cliponaxis=False,
                 text=[f"{n[c]:.0f}  ({rang[c]}{'re' if rang[c] == 1 else 'e'} sur 48)" for c in n.index],
                 hovertemplate="%{y} : %{x:.0f} sur 100<extra></extra>")
    fig.add_vline(x=50, line=dict(color="#666666", width=1, dash="dash"), annotation_text="équipe moyenne", annotation_position="top")
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont_size=15)
    fig.update_xaxes(range=[0, 118], visible=False)

    t = a.notes["Moyenne"].nlargest(10)
    top = barres(t, [d.EQUIPES[i] for i in t.index], [BLEU if i == e else GRIS for i in t.index], horizontal=True,
                 text=[f"{v:.0f} · {d.parcours(i)}" for i, v in t.items()], textposition="outside", cliponaxis=False,
                 hovertemplate="<b>%{y}</b><br>moyenne : %{x:.0f} sur 100<extra></extra>")
    top.update_yaxes(autorange="reversed", showgrid=False)
    top.update_xaxes(range=[0, 125], visible=False)
    return html.Div([html.P([html.B(f"{d.EQUIPES[e]} · {d.parcours(e)}. "), resume(e)], className="constat"), graphique(fig, 300, haut=34)]), graphique(top, 420)
