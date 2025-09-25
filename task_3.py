# task_3.py
#!/usr/bin/env python3
"""
Алгоритм Дейкстри з використанням бінарної купи (heapq).
- Зважений орієнтований граф без від’ємних ваг.
- Обчислює найкоротші відстані від джерела до всіх вершин.
- Вміє відновлювати шлях до кожної вершини.

Запуск демо:
    python task_3.py
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Hashable, Iterable, List, Tuple, Optional
import heapq


# Узагальнені типи: вершина та вага ребра
Vertex = Hashable
Weight = float


@dataclass
class Graph:
    """Спискове подання графа: {u: [(v, w), ...]}"""
    adj: Dict[Vertex, List[Tuple[Vertex, Weight]]] = field(default_factory=dict)

    def add_vertex(self, u: Vertex) -> None:
        """Додати вершину, якщо її ще немає у графі."""
        if u not in self.adj:
            self.adj[u] = []

    def add_edge(self, u: Vertex, v: Vertex, w: Weight, undirected: bool = False) -> None:
        """
        Додати ребро u -> v з вагою w. Якщо undirected=True — також v -> u.
        Кидає ValueError для від’ємних ваг (умова застосовності Дейкстри).
        """
        if w < 0:
            raise ValueError("Алгоритм Дейкстри потребує невід’ємних ваг ребер.")
        self.add_vertex(u)
        self.add_vertex(v)
        self.adj[u].append((v, w))
        if undirected:
            self.adj[v].append((u, w))

    def vertices(self) -> Iterable[Vertex]:
        """Повертає ітератор по вершинах графа."""
        return self.adj.keys()


def dijkstra(g: Graph, src: Vertex) -> Tuple[Dict[Vertex, float], Dict[Vertex, Optional[Vertex]]]:
    """
    Обчислити найкоротші відстані та батьків (для відновлення шляху) від вершини src
    за допомогою бінарної купи.

    Повертає:
        dist:   мінімальна відстань від src до кожної вершини (∞, якщо недосяжна)
        parent: попередник на найкоротшому шляху (None для src або недосяжних)
    """
    # Ініціалізація відстаней та батьків
    dist: Dict[Vertex, float] = {u: float("inf") for u in g.vertices()}
    parent: Dict[Vertex, Optional[Vertex]] = {u: None for u in g.vertices()}
    if src not in dist:
        # Якщо джерела ще нема у графі — додаємо як ізольовану вершину
        g.add_vertex(src)
        dist[src] = 0.0
        parent[src] = None

    dist[src] = 0.0

    # Мін-купа з пар (поточна_відстань, вершина)
    heap: List[Tuple[float, Vertex]] = [(0.0, src)]

    # "Ліниве" зменшення-ключа: додаємо нові пари; застарілі ігноруємо перевіркою dist
    while heap:
        d, u = heapq.heappop(heap)
        if d != dist[u]:
            continue  # застарілий запис

        # Релаксація усіх вихідних ребер з u
        for v, w in g.adj.get(u, []):
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(heap, (nd, v))

    return dist, parent


def reconstruct_path(parent: Dict[Vertex, Optional[Vertex]], target: Vertex) -> List[Vertex]:
    """
    Відновити шлях до вершини 'target' використовуючи мапу 'parent'.
    Повертає порожній список, якщо шляху немає (target недосяжна).
    """
    if target not in parent:
        return []
    path: List[Vertex] = []
    cur: Optional[Vertex] = target
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path


# ---------------------- Демо та базова перевірка ---------------------- #

def _build_sample_graph() -> Graph:
    """
    Побудова невеликого неорієнтованого зваженого графа:

        A --1-- B --2-- C
        |       |      |
        4       1      3
        |       |      |
        D --1-- E --1-- F
    """
    g = Graph()
    edges = [
        ("A", "B", 1.0), ("B", "C", 2.0), ("C", "F", 3.0),
        ("A", "D", 4.0), ("B", "E", 1.0), ("D", "E", 1.0), ("E", "F", 1.0),
    ]
    for u, v, w in edges:
        g.add_edge(u, v, w, undirected=True)
    return g


def _demo() -> None:
    """Запуск прикладу: обчислити відстані та шляхи від A до інших вершин."""
    g = _build_sample_graph()
    src = "A"
    dist, parent = dijkstra(g, src)

    print(f"Джерело: {src}")
    for v in sorted(g.vertices()):
        d = dist.get(v, float("inf"))
        path = reconstruct_path(parent, v)
        if d == float("inf"):
            print(f"{v:>2}: недосяжна")
        else:
            print(f"{v:>2}: dist={d:.2f}, path={' -> '.join(map(str, path))}")


if __name__ == "__main__":
    _demo()
