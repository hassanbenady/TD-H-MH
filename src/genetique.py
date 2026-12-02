"""Algorithmes génétiques : sac à dos, TSP à 5 villes, ordonnancement de maintenance."""
import random

# ---------------------------------------------------------------- sac à dos
from recherche_taboue import POIDS, VALEURS, CAPACITE


def fitness_sac(x):
    p = sum(a * b for a, b in zip(POIDS, x))
    return sum(a * b for a, b in zip(VALEURS, x)) if p <= CAPACITE else 0


def roulette(pop, fits, rng):
    total = sum(fits)
    if total == 0:
        return rng.choice(pop)
    r, cumul = rng.uniform(0, total), 0
    for ind, f in zip(pop, fits):
        cumul += f
        if cumul >= r:
            return ind
    return pop[-1]


def ag_sac(taille=10, generations=30, pc=0.8, pm=0.05, graine=7):
    rng = random.Random(graine)
    n = len(POIDS)
    pop = [[rng.randint(0, 1) for _ in range(n)] for _ in range(taille)]
    best = max(pop, key=fitness_sac)
    courbe = []
    for _ in range(generations):
        fits = [fitness_sac(x) for x in pop]
        suivante = [list(best)]                       # élitisme
        while len(suivante) < taille:
            a, b = roulette(pop, fits, rng), roulette(pop, fits, rng)
            if rng.random() < pc:
                k = rng.randint(1, n - 1)
                a, b = a[:k] + b[k:], b[:k] + a[k:]
            for enfant in (a, b):
                enfant = [1 - g if rng.random() < pm else g for g in enfant]
                suivante.append(enfant)
        pop = suivante[:taille]
        best = max(pop + [best], key=fitness_sac)
        courbe.append(fitness_sac(best))
    return best, fitness_sac(best), courbe


# ---------------------------------------------------------------- TSP 5 villes
VILLES = "ABCDE"
D5 = [[0, 2, 9, 10, 7], [2, 0, 6, 4, 3], [9, 6, 0, 8, 5],
      [10, 4, 8, 0, 6], [7, 3, 5, 6, 0]]


def long5(t):
    return sum(D5[t[i]][t[(i + 1) % len(t)]] for i in range(len(t)))


def croisement_ox(p1, p2, rng):
    n = len(p1)
    i, j = sorted(rng.sample(range(n), 2))
    enfant = [None] * n
    enfant[i:j + 1] = p1[i:j + 1]
    reste = [g for g in p2 if g not in enfant]
    for k in range(n):
        if enfant[k] is None:
            enfant[k] = reste.pop(0)
    return enfant


def ag_tsp(taille=10, generations=30, pc=0.8, pm=0.1, graine=3):
    rng = random.Random(graine)
    pop = [rng.sample(range(5), 5) for _ in range(taille)]
    best = min(pop, key=long5)
    courbe = []
    for _ in range(generations):
        fits = [1.0 / long5(t) for t in pop]          # on maximise 1/longueur
        suivante = [list(best)]
        while len(suivante) < taille:
            a, b = roulette(pop, fits, rng), roulette(pop, fits, rng)
            e = croisement_ox(a, b, rng) if rng.random() < pc else list(a)
            if rng.random() < pm:
                i, j = rng.sample(range(5), 2)
                e[i], e[j] = e[j], e[i]
            suivante.append(e)
        pop = suivante
        best = min(pop + [best], key=long5)
        courbe.append(long5(best))
    return best, long5(best), courbe


# ---------------------------------------------------------------- maintenance
CAP = [20, 15, 35, 40, 15, 15, 10]
MOTIFS = [["1100", "0110", "0011"]] * 2 + [["1000", "0100", "0010", "0001"]] * 5
DEMANDE = [80, 90, 65, 70]
TOTAL = sum(CAP)


def reserves(ch):
    return [TOTAL - DEMANDE[t] - sum(c for c, m in zip(CAP, ch) if m[t] == "1")
            for t in range(4)]


def fit_maint(ch):
    r = reserves(ch)
    return 0 if min(r) < 0 else min(r)


def ag_maint(taille=50, generations=100, pc=0.8, pm=0.3, graine=42):
    rng = random.Random(graine)
    nouveau = lambda: [rng.choice(m) for m in MOTIFS]
    pop = [nouveau() for _ in range(taille)]
    best = max(pop, key=fit_maint)
    courbe = []
    for _ in range(generations):
        fits = [fit_maint(c) for c in pop]
        suivante = [list(best)]
        while len(suivante) < taille:
            a, b = roulette(pop, fits, rng), roulette(pop, fits, rng)
            if rng.random() < pc:
                k = rng.randint(1, 6)
                a, b = a[:k] + b[k:], b[:k] + a[k:]
            for e in (list(a), list(b)):
                if rng.random() < pm:                  # mutation par inversion
                    g = rng.choice([(0, 1), (2, 6)])
                    i, j = sorted(rng.sample(range(g[0], g[1] + 1), 2))
                    e[i:j + 1] = e[i:j + 1][::-1]
                suivante.append(e)
        pop = suivante[:taille]
        best = max(pop + [best], key=fit_maint)
        courbe.append(fit_maint(best))
    return best, fit_maint(best), reserves(best), courbe


if __name__ == "__main__":
    print(ag_sac()[:2])
    print(ag_tsp()[:2])
    print(ag_maint()[:3])
