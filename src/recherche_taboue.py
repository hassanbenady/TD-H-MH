"""Recherche taboue : moteur générique + trois applications
(sac à dos, voyageur de commerce, transport)."""
from collections import deque
from itertools import combinations, product


def recherche_taboue(init, voisins, cout, nb_iter, taille_taboue, maximiser=False):
    """Recherche taboue générique.

    voisins(sol) -> liste de (mouvement, solution_voisine, mouvement_inverse)
    Critère d'aspiration : un mouvement tabou est accepté s'il bat le meilleur.
    Retourne (meilleure, historique) ; historique = lignes par itération.
    """
    signe = -1 if maximiser else 1
    f = lambda s: signe * cout(s)          # on minimise toujours f
    courante, meilleure = init, init
    taboue = deque(maxlen=taille_taboue)
    hist = []
    for it in range(1, nb_iter + 1):
        candidats = []
        for mv, sol, inverse in voisins(courante):
            if mv in taboue and not f(sol) < f(meilleure):
                continue
            candidats.append((f(sol), mv, sol, inverse))
        if not candidats:
            break
        _, mv, courante, inverse = min(candidats, key=lambda c: c[0])
        taboue.append(inverse)
        if f(courante) < f(meilleure):
            meilleure = courante
        hist.append((it, mv, courante, cout(courante), cout(meilleure), list(taboue)))
    return meilleure, hist


# ---------- Sac à dos (vecteur binaire, mouvement = inverser un bit) ----------
POIDS = [2, 3, 4, 5, 3]
VALEURS = [6, 5, 8, 9, 7]
CAPACITE = 10


def valeur_sac(x, penalite=True):
    p = sum(w * b for w, b in zip(POIDS, x))
    v = sum(w * b for w, b in zip(VALEURS, x))
    return v if p <= CAPACITE else (-1 if penalite else v)


def voisins_sac(x):
    for i in range(len(x)):
        y = list(x)
        y[i] = 1 - y[i]
        yield i, tuple(y), i


def sac_taboue(nb_iter=10, taille=3):
    init = (0,) * len(POIDS)
    return recherche_taboue(init, lambda s: list(voisins_sac(s)), valeur_sac,
                            nb_iter, taille, maximiser=True)


# ---------- Voyageur de commerce (échange de deux villes) ----------
def longueur_tournee(t, dist):
    chemin = list(t) + [t[0]]
    total = 0
    for a, b in zip(chemin, chemin[1:]):
        if (a, b) not in dist:
            return float("inf")
        total += dist[(a, b)]
    return total


def voisins_echange(t):
    # la première ville reste fixe
    for i, j in combinations(range(1, len(t)), 2):
        u = list(t)
        u[i], u[j] = u[j], u[i]
        mv = tuple(sorted((t[i], t[j])))
        yield mv, tuple(u), mv


def tsp_taboue(dist, init, nb_iter=10, taille=3):
    cout = lambda t: longueur_tournee(t, dist)
    return recherche_taboue(tuple(init), lambda s: list(voisins_echange(s)),
                            cout, nb_iter, taille)


# ---------- Transport (2 dépôts, 3 magasins) ----------
COUTS = [[5, 3, 4], [6, 7, 2]]
STOCKS = [8, 9]
DEMANDES = [4, 5, 8]


def livraisons_d2(x1):
    return tuple(d - a for d, a in zip(DEMANDES, x1))


def cout_transport(x1):
    x2 = livraisons_d2(x1)
    return (sum(c * a for c, a in zip(COUTS[0], x1))
            + sum(c * a for c, a in zip(COUTS[1], x2)))


def realisable(x1):
    x2 = livraisons_d2(x1)
    return (all(0 <= a <= d for a, d in zip(x1, DEMANDES))
            and sum(x1) <= STOCKS[0] and sum(x2) <= STOCKS[1])


def voisins_transport(x1):
    for j, k in product(range(3), repeat=2):
        if j == k:
            continue
        y = list(x1)
        y[j] -= 1
        y[k] += 1
        if realisable(y):
            yield (j, k), tuple(y), (k, j)


def transport_taboue(init=(4, 3, 1), nb_iter=10, taille=3):
    return recherche_taboue(init, lambda s: list(voisins_transport(s)),
                            cout_transport, nb_iter, taille)


def optimum_transport():
    sols = [x for x in product(range(9), repeat=3) if realisable(x)]
    return min(sols, key=cout_transport)


if __name__ == "__main__":
    m, h = sac_taboue()
    print("Sac à dos :", m, valeur_sac(m))
    m, h = transport_taboue()
    print("Transport :", m, livraisons_d2(m), cout_transport(m), "optimum", optimum_transport())
