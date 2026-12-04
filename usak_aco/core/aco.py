"""Yönlü maliyet matrisi üzerinde karınca kolonisi optimizasyonu."""
import numpy as np


def route_cost(matrix, route):
    return float(sum(matrix[a, b] for a, b in zip(route, route[1:])))


def aco(matrix, start=0, ants=30, iterations=100, alpha=1.0,
        beta=3.0, evaporation=0.4, closed=False, seed=42):
    """En iyi bulunan rota, maliyet ve iterasyon geçmişini döndürür.

    Matris metre veya saniye cinsinden olabilir. Başlangıç sabittir.
    closed=True ise ekip ilk noktaya geri döner.
    """
    matrix = np.asarray(matrix, dtype=float)
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1] or len(matrix) < 2:
        raise ValueError('Kare bir maliyet matrisi gerekli.')
    n = len(matrix)
    off = ~np.eye(n, dtype=bool)
    if not np.all(np.isfinite(matrix[off])) or np.any(matrix[off] <= 0):
        raise ValueError('Köşegen dışındaki maliyetler sonlu ve pozitif olmalı.')
    if not (0 <= start < n and ants >= 1 and iterations >= 1 and
            0 < evaporation < 1 and alpha >= 0 and beta >= 0):
        raise ValueError('Geçersiz ACO parametresi.')
    rng = np.random.default_rng(seed)
    pheromone = np.ones((n, n))
    heuristic = np.zeros((n, n))
    heuristic[off] = 1 / matrix[off]
    # Q maliyet ölçeğine göre ayarlanır (metre ve saniyede benzer davranış).
    q = float(np.median(matrix[off]) * n)
    best_route, best_cost, history = None, float('inf'), []
    for _ in range(iterations):
        tours = []
        for _ in range(ants):
            route = [start]
            remaining = set(range(n)) - {start}
            while remaining:
                current = route[-1]
                candidates = np.array(sorted(remaining), dtype=int)
                # p_ij ∝ tau_ij^alpha * eta_ij^beta
                # Log ölçeği aşırı küçük/büyük ağırlıklarda kararlılık sağlar.
                log_w = alpha * np.log(pheromone[current, candidates]) + beta * np.log(heuristic[current, candidates])
                weights = np.exp(log_w - log_w.max())
                nxt = int(rng.choice(candidates, p=weights / weights.sum()))
                route.append(nxt)
                remaining.remove(nxt)
            if closed:
                route.append(start)
            cost = route_cost(matrix, route)
            tours.append((route, cost))
            if cost < best_cost:
                best_route, best_cost = route.copy(), cost
        # Önce buharlaşma, sonra her karıncanın geçtiği yönlü kenarlara katkı.
        pheromone *= 1 - evaporation
        for route, cost in tours:
            for a, b in zip(route, route[1:]):
                pheromone[a, b] += q / cost
        np.clip(pheromone, 1e-12, 1e12, out=pheromone)
        history.append(best_cost)
    return best_route, best_cost, history
