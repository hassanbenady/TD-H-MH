"""Colonie de fourmis (ACO) : tournée de 4 villes, choix de modules (sac à dos)."""
import random

# ------------------------------------------------------------- 4 villes
VILLES = "ABCD"
D4 = [[0, 6, 5, 8], [6, 0, 4, 4], [5, 4, 0, 5], [8, 4, 5, 0]]


def longueur(t):
    return sum(D4[t[i]][t[(i + 1) % len(t)]] for i in range(len(t)))


def aco_tsp(alpha=1, beta=1, rho=0.1, Q=20, tau0=1.0, fourmis=10, iterations=50, graine=5):
    rng = random.Random(graine)
    n = len(D4)
    tau = [[tau0] * n for _ in range(n)]
    best, lbest = None, float("inf")
    for _ in range(iterations):
        tournees = []
        for _ in range(fourmis):
            t = [rng.randrange(n)]
            while len(t) < n:
                i = t[-1]
                libres = [j for j in range(n) if j not in t]
                w = [tau[i][j] ** alpha * (1 / D4[i][j]) ** beta for j in libres]
                t.append(rng.choices(libres, w)[0])
            tournees.append(t)
        for i in range(n):                              # évaporation
            for j in range(n):
                tau[i][j] *= 1 - rho
        for t in tournees:                              # dépôt Q / L
            L = longueur(t)
            if L < lbest:
                best, lbest = list(t), L
            for k in range(n):
                a, b = t[k], t[(k + 1) % n]
                tau[a][b] += Q / L
                tau[b][a] += Q / L
    return "".join(VILLES[i] for i in best), lbest


def toutes_tournees():
    from itertools import permutations
    res = []
    for p in permutations(range(1, 4)):
        t = (0,) + p
        res.append(("-".join(VILLES[i] for i in t) + "-A", longueur(t)))
    return sorted(res, key=lambda r: r[1])


# ------------------------------------------------------------- modules
CREDITS = [8, 5, 2, 7, 4]
HEURES = [24, 20, 30, 40, 12]
LIMITE = 50


def distance_modules(i, j):
    return abs(HEURES[i] / CREDITS[i] - HEURES[j] / CREDITS[j]) + 1


def probabilites_depuis(i, candidats, alpha=2, beta=2, tau0=2):
    poids = {j: tau0 ** alpha * (1 / distance_modules(i, j)) ** beta for j in candidats}
    s = sum(poids.values())
    return {j + 1: p / s for j, p in poids.items()}


def aco_modules(fourmis=20, iterations=100, alpha=1, beta=2, rho=0.5, Q=1.0,
                tau0=0.1, graine=42):
    rng = random.Random(graine)
    n = len(CREDITS)
    tau = [tau0] * n
    best, vbest = None, -1
    for _ in range(iterations):
        solutions = []
        for _ in range(fourmis):
            choisis, h = [], 0
            while True:
                ok = [i for i in range(n) if i not in choisis and h + HEURES[i] <= LIMITE]
                if not ok:
                    break
                w = [tau[i] ** alpha * (CREDITS[i] / HEURES[i]) ** beta for i in ok]
                i = rng.choices(ok, w)[0]
                choisis.append(i)
                h += HEURES[i]
            val = sum(CREDITS[i] for i in choisis)
            solutions.append((choisis, val))
            if val > vbest:
                best, vbest = sorted(choisis), val
        tau = [t * (1 - rho) for t in tau]
        for choisis, val in solutions:
            for i in choisis:
                tau[i] += Q * val / sum(CREDITS)
    return [i + 1 for i in best], vbest


if __name__ == "__main__":
    print(toutes_tournees())
    print(aco_tsp())
    print(probabilites_depuis(0, [1, 2, 3, 4]))
    print(aco_modules())
