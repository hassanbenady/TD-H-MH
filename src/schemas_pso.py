"""TD4 : théorème des schémas et optimisation par essaim de particules (PSO)."""
import random


def instances(schema, population):
    return [s for s, _ in population
            if all(c == "*" or c == b for c, b in zip(schema, s))]


def ordre(schema):
    return sum(c != "*" for c in schema)


def longueur_definissante(schema):
    pos = [i for i, c in enumerate(schema) if c != "*"]
    return pos[-1] - pos[0]


def attendu(schema, population, pc, pm):
    """m(H,1) ≈ m(H,0)·f(H)/f̄·[1 − pc·δ/(L−1)]·(1−pm)^o."""
    L = len(population[0][0])
    fbar = sum(f for _, f in population) / len(population)
    fits = [f for s, f in population if s in instances(schema, population)]
    m0 = len(fits)
    fH = sum(fits) / m0
    survie_cx = 1 - pc * longueur_definissante(schema) / (L - 1)
    survie_mut = (1 - pm) ** ordre(schema)
    return m0, fH, fbar, m0 * fH / fbar * survie_cx * survie_mut


def f(x):
    return -x * x + 4 * x


def pso(xs=(2, 4, -1), iterations=30, inertie=0.8, c2=2, c3=2, graine=0, r=None):
    """PSO sur f(x) = -x² + 4x dans [-5, 5]. Si r est donné, r2 = r3 = r."""
    rng = random.Random(graine)
    x, v = list(xs), [0.0] * len(xs)
    pbest = list(x)
    gbest = max(x, key=f)
    traces = [(list(x), list(v), list(pbest), gbest)]
    for _ in range(iterations):
        for i in range(len(x)):
            r2, r3 = (r, r) if r is not None else (rng.random(), rng.random())
            v[i] = inertie * v[i] + c2 * r2 * (pbest[i] - x[i]) + c3 * r3 * (gbest - x[i])
            x[i] = min(5, max(-5, x[i] + v[i]))
            if f(x[i]) > f(pbest[i]):
                pbest[i] = x[i]
            if f(pbest[i]) > f(gbest):
                gbest = pbest[i]
        traces.append((list(x), list(v), list(pbest), gbest))
    return gbest, f(gbest), traces


if __name__ == "__main__":
    P1 = [("10001", 20), ("11100", 10), ("00011", 5), ("01110", 15)]
    for h in ("1****", "0**10"):
        print(h, attendu(h, P1, 0.1, 0.01))
    P2 = [("110001", 20), ("110111", 30), ("011001", 16), ("000010", 14)]
    for h in ("1*0**1", "0**0**"):
        print(h, attendu(h, P2, 0.6, 0.01))
    print(pso(r=1, iterations=1)[2][1])
    print(pso()[:2])
