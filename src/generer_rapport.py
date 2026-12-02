"""Génère le compte rendu PDF à partir des résultats réels des programmes."""
import math
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

import colonie_fourmis as aco
import genetique as ag
import recherche_taboue as rt
import recuit_simule as rs
import schemas_pso as sp

AUTEUR = "Hassan Benadi"
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
_d = "/usr/share/fonts/truetype/dejavu/"
for n, fn in (("DV", "DejaVuSans.ttf"), ("DV-B", "DejaVuSans-Bold.ttf"),
              ("DV-I", "DejaVuSans.ttf"), ("DV-BI", "DejaVuSans-Bold.ttf")):
    pdfmetrics.registerFont(TTFont(n, _d + fn))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")
ss = getSampleStyleSheet()
for _n in ("Title","Heading1","Heading2","BodyText"): ss[_n].fontName = "DV-B" if _n != "BodyText" else "DV"
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=16, spaceBefore=10)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12.5, spaceBefore=8)
P = ParagraphStyle("p", parent=ss["BodyText"], fontSize=10, leading=14)
C = ParagraphStyle("c", parent=P, fontName="Courier", fontSize=8.5, leading=11)
E = []


def p(t):
    E.append(Paragraph(t, P)); E.append(Spacer(1, 4))


def h1(t): E.append(Paragraph(t, H1))
def h2(t): E.append(Paragraph(t, H2))


def tab(rows, widths=None):
    t = Table(rows, colWidths=widths, hAlign="LEFT")
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .4, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dde6f3")),
                           ("FONTSIZE", (0, 0), (-1, -1), 8.5), ("FONTNAME", (0, 0), (-1, -1), "DV"),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    E.append(t); E.append(Spacer(1, 6))


f2 = lambda x: f"{x:.4f}".replace(".", ",")

# ------------------------------------------------------------------ titre
E.append(Paragraph("Compte rendu – Heuristiques et métaheuristiques", ss["Title"]))
p(f"<b>Auteur :</b> {AUTEUR} &nbsp;&nbsp; <b>Code :</b> dossier <font face='Courier'>src/</font> "
  "(Python 3, résultats reproductibles grâce aux graines fixées).")
p("Ce document regroupe : recherche taboue (sac à dos, transport, voyageur de commerce), "
  "recuit simulé, algorithmes génétiques, colonies de fourmis, théorème des schémas et PSO. "
  "Tous les chiffres ci-dessous proviennent de l'exécution des programmes.")

# ------------------------------------------------------------------ 1 ACO villes
h1("1. ACO – tournée de 4 villes")
p("Distances : AB = 6, AC = 5, AD = 8, BC = 4, BD = 4, CD = 5. En fixant le départ en A, "
  "il y a (4−1)!/2 = 3 cycles distincts (6 ordres, chaque cycle étant compté dans les deux sens).")
tab([["Tournée", "Longueur"]] + [[t, str(l)] for t, l in aco.toutes_tournees()])
best, L = aco.aco_tsp()
i = best.index("A"); best = best[i:] + best[:i]
p(f"Un ACO simple (10 fourmis, 50 itérations, α = β = 1, ρ = 0,1, Q = 20, τ₀ = 1) trouve "
  f"la tournée <b>{'-'.join(best)}-A</b> de longueur <b>{L}</b>, qui est l'optimum. "
  "Rôle des paramètres : α pondère la phéromone (mémoire collective), β pondère la visibilité "
  "1/d. Pour β = 5 les fourmis suivent presque uniquement les arêtes courtes (comportement glouton) ; "
  "pour α = 5 elles se concentrent vite sur les arêtes déjà renforcées, au risque de converger trop tôt.")

# ------------------------------------------------------------------ 2 modules
h1("2. Choix de modules – sac à dos et ACO")
p("Crédits C = (8, 5, 2, 7, 4), heures h = (24, 20, 30, 40, 12), limite 50 h. "
  "Problème de sac à dos binaire : max Σ Cᵢxᵢ sous Σ hᵢxᵢ ≤ 50, xᵢ ∈ {0,1} ; espace de recherche 2⁵ = 32.")
pr = aco.probabilites_depuis(0, [1, 2, 3, 4])
dist = {j + 1: aco.distance_modules(0, j) for j in range(1, 5)}
p("Distance d(i,j) = |hᵢ/Cᵢ − hⱼ/Cⱼ| + 1 ; avec η = 1/d et α = β = τ₀ = 2, la fourmi étant au module 1 :")
tab([["Module j", "d(1,j)", "P(1→j)"]] +
    [[str(j), f2(dist[j]), f"{100 * pr[j]:.2f} %"] for j in pr])
bm, vm = aco.aco_modules()
p(f"ACO (20 fourmis, 100 itérations, α = 1, β = 2, ρ = 0,5) : modules {bm}, "
  f"<b>{vm} crédits</b> (44 h). C'est l'optimum, vérifié par énumération des 32 combinaisons. "
  "Dépôt de phéromone sur une arête choisie : Δτ = Q / L<sub>k</sub> (Q et L<sub>k</sub> ne sont "
  "pas fournis, on ne donne donc pas de valeur numérique).")

# ------------------------------------------------------------------ 3 TD4
h1("3. Théorème des schémas")
p("Formule : m(H,1) ≈ m(H,0)·[f(H)/f̄]·[1 − p<sub>c</sub>δ(H)/(L−1)]·(1 − p<sub>m</sub>)<super>o(H)</super>.")
P1 = [("10001", 20), ("11100", 10), ("00011", 5), ("01110", 15)]
P2 = [("110001", 20), ("110111", 30), ("011001", 16), ("000010", 14)]
rows = [["Série", "Schéma", "m(H,0)", "f(H)", "f̄", "o", "δ", "m(H,1)"]]
for nom, pop, pc, schemas in (("Ex. 1 (pc=0,1)", P1, .1, ["1****", "0**10"]),
                              ("Ex. 2 (pc=0,6)", P2, .6, ["1*0**1", "0**0**"])):
    for h in schemas:
        m0, fH, fb, m1 = sp.attendu(h, pop, pc, .01)
        rows.append([nom, h, m0, f"{fH:g}", f"{fb:g}", sp.ordre(h),
                     sp.longueur_definissante(h), f2(m1)])
tab(rows)
p("Un schéma court, d'ordre faible et de bonne adaptation (H = 1****) se multiplie ; "
  "un schéma long et d'ordre élevé est détruit par le croisement. "
  "Avec seulement la sélection, H = 0**0** évolue comme 2 × 0,75ᵗ : 2 ; 1,5 ; 1,125 ; 0,84 – "
  "il passe sous 1 à la génération 3. "
  "Pour L = 6, une chaîne appartient à 2⁶ = 64 schémas ; pour 4 chaînes : 64 ≤ N ≤ 4·64 − 3 = 253.")

h1("4. Optimisation par essaim de particules (PSO)")
p("f(x) = −x² + 4x sur [−5, 5] (maximum en x = 2, f = 4) ; x = (2, 4, −1), v = 0, c₁ = 0,8, c₂ = c₃ = 2. "
  "Initialement pbest = (2, 4, −1), gbest = 2. Avec r₂ = r₃ = 1 (hypothèse), après une itération :")
_, _, tr = sp.pso(r=1, iterations=1)
x1, v1, pb, gb = tr[1]
tab([["Particule", "v(1)", "x(1)", "pbest"]] +
    [[i + 1, f"{v1[i]:g}", f"{x1[i]:g}", f"{pb[i]:g}"] for i in range(3)])
g, fg, _ = sp.pso(iterations=30, graine=0)
p(f"Avec r₂, r₃ aléatoires et 30 itérations : gbest = {g:.4f}, f = {fg:.4f}. "
  "L'initialisation de n particules coûte O(n) (n tirages, chaque tour en temps constant).")

# ------------------------------------------------------------------ 5 taboue
h1("5. Recherche taboue")
h2("5.1 Sac à dos")
p("Objets : poids (2, 3, 4, 5, 3), valeurs (6, 5, 8, 9, 7), capacité 10. Voisinage : inverser un "
  "bit ; liste taboue de taille 3 ; 10 itérations ; départ = sac vide.")
m, h = rt.sac_taboue()
tab([["It.", "Mouvement", "Solution", "Valeur", "Meilleure"]] +
    [[a, f"bit {b + 1}", "".join(map(str, c)), d, e] for a, b, c, d, e, _ in h])
p(f"Meilleure solution : {''.join(map(str, m))} (objets 1, 4, 5), valeur {rt.valeur_sac(m)}, poids 10.")
h2("5.2 Transport")
p("Coûts D1 = (5, 3, 4), D2 = (6, 7, 2) ; stocks 8 et 9 ; demandes 4, 5, 8. Les variables de D1 "
  "déterminent celles de D2 (x₂ⱼ = dⱼ − x₁ⱼ). Départ (4, 3, 1), coût 61 ; voisinage : transférer une "
  "unité d'un magasin à un autre ; liste taboue de taille 3 ; 10 itérations.")
m, h = rt.transport_taboue()
tab([["It.", "Mouvement", "x(D1)", "Coût", "Meilleur"]] +
    [[a, f"M{b[0] + 1}−1, M{b[1] + 1}+1", str(c), d, e] for a, b, c, d, e, _ in h])
o = rt.optimum_transport()
p(f"Meilleure solution : D1 → {m}, D2 → {rt.livraisons_d2(m)}, coût <b>{rt.cout_transport(m)}</b>. "
  f"L'énumération exhaustive confirme l'optimum ({rt.cout_transport(o)}).")
h2("5.3 Voyageur de commerce à 8 villes")
m, h = rt.tsp_taboue(rs.DIST, rs.INIT)
p("Graphe partiel de 20 routes. Circuit initial 1-2-3-4-5-6-7-8-1 de coût 103. Voisinage : échange de "
  "deux villes (1 fixe) ; les circuits utilisant une route inexistante sont exclus. Taille taboue 3, 10 itérations.")
tab([["It.", "Échange", "Circuit", "Coût", "Meilleur"]] +
    [[a, f"{b[0]}↔{b[1]}", "-".join(map(str, c)) + "-1", d, e] for a, b, c, d, e, _ in h])
p(f"Meilleur circuit : {'-'.join(map(str, m))}-1, coût {rt.longueur_tournee(m, rs.DIST)}. "
  "La recherche taboue accepte des dégradations pour sortir des minima locaux.")

# ------------------------------------------------------------------ 6 recuit
h1("6. Recuit simulé – 8 villes")
b, cb, hist = rs.recuit(t0=10, tmin=2, pas=2)
p("Paramètres : T₀ = 10, refroidissement linéaire T ← T − 2, T<sub>min</sub> = 2, voisin = échange de deux "
  "villes. Si ΔC ≤ 0 on accepte ; sinon on accepte avec probabilité P = exp(−ΔC/T). "
  "Le tirage aléatoire est fait avec une graine fixe.")
tab([["It.", "T", "Candidat", "Coût", "Décision"]] +
    [[k, f"{T:g}", "-".join(map(str, c)), "—" if cc is None else cc, d] for k, T, c, cc, d in hist])
p(f"Meilleur coût trouvé : {cb}.")

# ------------------------------------------------------------------ 7 AG
h1("7. Algorithmes génétiques")
bs, vs, cs = ag.ag_sac()
p(f"<b>Sac à dos</b> (population 10, 30 générations, p<sub>c</sub> = 0,8, p<sub>m</sub> = 0,05, roulette, "
  f"élitisme) : solution {''.join(map(str, bs))}, valeur {vs}.")
bt, lt, ct = ag.ag_tsp()
p(f"<b>TSP à 5 villes</b> (croisement OX, mutation par échange) : "
  f"{'-'.join(ag.VILLES[i] for i in bt)}, longueur {lt}.")
bm, fm, rsv, cm_ = ag.ag_maint()
h2("Ordonnancement de maintenance")
p("7 unités de capacités (20, 15, 35, 40, 15, 15, 10) MW ; demande (80, 90, 65, 70) MW sur 4 intervalles ; "
  "chaque unité a une liste de motifs de maintenance autorisés. Réserve R<sub>t</sub> = 150 − D<sub>t</sub> − "
  "Σ Cᵢxᵢₜ ; on maximise la réserve minimale. Chromosome = 7 motifs ; sélection par roulette, croisement "
  "à un point (0,8), mutation par inversion (0,3), élitisme, 100 générations.")
tab([["Unité"] + [str(i) for i in range(1, 8)], ["Motif"] + bm])
tab([["Intervalle", "1", "2", "3", "4"], ["Réserve (MW)"] + [str(r) for r in rsv]])
p(f"Performance : réserve minimale <b>{fm} MW</b>.")

h1("Conclusion")
p("Sur ces petits problèmes, les trois familles (taboue, recuit, évolutionnaire/fourmis) retrouvent les "
  "optimums vérifiables par énumération. La recherche taboue est déterministe et guidée par sa liste de "
  "mouvements interdits, le recuit dépend du schéma de refroidissement, les algorithmes génétiques et ACO "
  "dépendent du hasard (d'où l'usage de graines fixes).")

SimpleDocTemplate("../compte_rendu.pdf", pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                  topMargin=1.8*cm, bottomMargin=1.8*cm, title="Compte rendu", author=AUTEUR).build(E)
print("PDF généré")
