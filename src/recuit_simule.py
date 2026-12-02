"""Recuit simulé pour le voyageur de commerce sur 8 villes (graphe partiel)."""
import math
import random
from recherche_taboue import longueur_tournee

ROUTES = {
    (1, 2): 14, (1, 3): 15, (1, 8): 17, (2, 3): 13, (2, 4): 14, (2, 5): 20,
    (2, 8): 21, (3, 4): 11, (3, 5): 21, (3, 6): 17, (3, 7): 9, (3, 8): 9,
    (4, 5): 11, (4, 6): 10, (4, 7): 8, (4, 8): 20, (5, 6): 15, (5, 7): 18,
    (6, 7): 9, (7, 8): 13,
}
DIST = {**ROUTES, **{(b, a): d for (a, b), d in ROUTES.items()}}
INIT = (1, 2, 3, 4, 5, 6, 7, 8)


def recuit(init=INIT, t0=10.0, tmin=2.0, pas=2.0, graine=1, nb_iter=200):
    """Refroidissement linéaire T <- T - pas ; voisin = échange de deux villes."""
    rng = random.Random(graine)
    cour, best = tuple(init), tuple(init)
    c_cour = c_best = longueur_tournee(cour, DIST)
    T, hist = t0, []
    for k in range(1, nb_iter + 1):
        if T < tmin:
            break
        # voisin réalisable : on retire au sort jusqu'à trouver un échange valide
        for _ in range(200):
            i, j = rng.sample(range(1, len(cour)), 2)
            cand = list(cour)
            cand[i], cand[j] = cand[j], cand[i]
            c_cand = longueur_tournee(cand, DIST)
            if c_cand != float("inf"):
                break
        else:
            c_cand = float("inf")
        if c_cand == float("inf"):
            hist.append((k, T, tuple(cand), None, "infaisable"))
        else:
            delta = c_cand - c_cour
            p = 1.0 if delta <= 0 else math.exp(-delta / T)
            ok = delta <= 0 or rng.random() < p
            hist.append((k, T, tuple(cand), c_cand, "accepté" if ok else "rejeté"))
            if ok:
                cour, c_cour = tuple(cand), c_cand
                if c_cour < c_best:
                    best, c_best = cour, c_cour
        T -= pas
    return best, c_best, hist


if __name__ == "__main__":
    b, c, h = recuit()
    print(b, c)
