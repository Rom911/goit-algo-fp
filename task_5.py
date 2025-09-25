# task_5.py
#!/usr/bin/env python3
"""
Візуалізація обходів бінарного дерева:
- DFS (глибина) на стеку (ітеративно)
- BFS (ширина) на черзі (ітеративно)

Кожен вузол при відвідуванні отримує унікальний відтінок (hex),
що стає світлішим у міру проходження порядку обходу.

Запуск прикладу:
    python task_5.py
"""

from __future__ import annotations
import uuid
from collections import deque
from typing import List, Optional, Dict, Iterable, Tuple

# ---- перевірка залежностей ----
try:
    import networkx as nx
    import matplotlib.pyplot as plt
except ModuleNotFoundError as e:
    missing = str(e).split("'")[1]
    raise SystemExit(
        f"Пакет '{missing}' не знайдено.\n"
        "Встанови залежності командою:\n"
        "  pip install networkx matplotlib"
    )


# ===================== БАЗОВІ СТРУКТУРИ (як у task_4) ===================== #

class Node:
    def __init__(self, key, color: str = "#87CEEB"):  # skyblue за замовчуванням
        self.left: Optional[Node] = None
        self.right: Optional[Node] = None
        self.val = key
        self.color = color           # колір відображення
        self.id = str(uuid.uuid4())  # унікальний id для графа


def add_edges(graph, node: Optional[Node], pos: Dict[str, Tuple[float, float]], x=0.0, y=0.0, layer=1):
    """Рекурсивно додає вершини/ребра і координати (лише для візуалізації)."""
    if node is None:
        return graph
    graph.add_node(node.id, color=node.color, label=str(node.val))
    if node.left:
        graph.add_edge(node.id, node.left.id)
        l = x - 1 / (2 ** layer)
        pos[node.left.id] = (l, y - 1)
        add_edges(graph, node.left, pos, x=l, y=y - 1, layer=layer + 1)
    if node.right:
        graph.add_edge(node.id, node.right.id)
        r = x + 1 / (2 ** layer)
        pos[node.right.id] = (r, y - 1)
        add_edges(graph, node.right, pos, x=r, y=y - 1, layer=layer + 1)
    return graph


def draw_tree(tree_root: Node, title: str = "Binary Tree"):
    """Малює дерево з кольорами, що зберігаються у node.color (hex)."""
    tree = nx.DiGraph()
    pos = {tree_root.id: (0, 0)}
    add_edges(tree, tree_root, pos)

    colors = [n[1]["color"] for n in tree.nodes(data=True)]
    labels = {n[0]: n[1]["label"] for n in tree.nodes(data=True)}

    plt.figure(figsize=(9, 6))
    plt.title(title)
    nx.draw(tree, pos=pos, labels=labels, arrows=False, node_size=2500, node_color=colors)
    plt.axis("off")
    plt.tight_layout()
    plt.show()


# ===================== ДОПОМІЖНІ ФУНКЦІЇ ДЛЯ КОЛЬОРІВ ===================== #

def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """'#RRGGBB' -> (R, G, B)"""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))  # type: ignore


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    """(R, G, B) -> '#RRGGBB'"""
    r, g, b = rgb
    return f"#{r:02X}{g:02X}{b:02X}"


def clamp(x: float, lo=0, hi=255) -> int:
    return max(lo, min(hi, int(round(x))))


def lerp(a: float, b: float, t: float) -> float:
    """Лінійна інтерполяція між a і b (t in [0,1])."""
    return a + (b - a) * t


def make_shades(base_hex: str, n: int, lighten_to: str = "#FFFFFF") -> List[str]:
    """
    Генерує n відтінків від "темного" базового кольору до світлого (за замовчуванням білий).
    Повертає список hex-рядків, де перший — найтемніший.
    """
    if n <= 0:
        return []
    base = hex_to_rgb(base_hex)
    target = hex_to_rgb(lighten_to)
    shades = []
    # t береться з рівномірним кроком у [0, 0.9] (щоб не доходити до чисто білого)
    for i in range(n):
        t = i / max(1, n - 1) * 0.9
        r = clamp(lerp(base[0], target[0], t))
        g = clamp(lerp(base[1], target[1], t))
        b = clamp(lerp(base[2], target[2], t))
        shades.append(rgb_to_hex((r, g, b)))
    return shades


# ===================== ІТЕРАТИВНІ ОБХОДИ (БЕЗ РЕКУРСІЇ) ===================== #

def dfs_iterative(root: Optional[Node]) -> List[Node]:
    """
    Обхід у глибину (preorder) за допомогою СТЕКА.
    Порядок: node, left, right (правого штовхаємо першим, щоб лівий знявся раніше).
    """
    if root is None:
        return []
    visited: List[Node] = []
    stack: List[Node] = [root]
    seen = set()
    while stack:
        u = stack.pop()
        if u.id in seen:
            continue
        seen.add(u.id)
        visited.append(u)
        # Спочатку правий, потім лівий — щоб лівий опрацювався раніше
        if u.right:
            stack.append(u.right)
        if u.left:
            stack.append(u.left)
    return visited


def bfs_iterative(root: Optional[Node]) -> List[Node]:
    """
    Обхід у ширину за допомогою ЧЕРГИ.
    """
    if root is None:
        return []
    visited: List[Node] = []
    q: deque[Node] = deque([root])
    seen = set([root.id])
    while q:
        u = q.popleft()
        visited.append(u)
        if u.left and u.left.id not in seen:
            seen.add(u.left.id)
            q.append(u.left)
        if u.right and u.right.id not in seen:
            seen.add(u.right.id)
            q.append(u.right)
    return visited


# ===================== КОЛОРИЗАЦІЯ ЗА ПОРЯДКОМ ОБХОДУ ===================== #

def colorize_by_order(order: List[Node], base_hex: str = "#1296F0") -> None:
    """
    Присвоює вузлам відтінки від темного до світлого у порядку обходу.
    base_hex — стартовий (темніший) колір.
    """
    shades = make_shades(base_hex, len(order), lighten_to="#FDFDFD")
    for node, color in zip(order, shades):
        node.color = color


# ===================== ПРИКЛАД ДЕРЕВА З ЗАВДАННЯ 4 ===================== #

def make_sample_tree() -> Node:
    """
    Дерево:
            0
          /   \
         4     1
        / \     \
       5  10     3
    """
    root = Node(0)
    root.left = Node(4)
    root.left.left = Node(5)
    root.left.right = Node(10)
    root.right = Node(1)
    root.right.right = Node(3)
    return root


# ===================== ДЕМОНСТРАЦІЯ ===================== #

def visualize_traversal(root: Node, mode: str = "bfs", base_hex: str = "#1296F0",
                        animate: bool = False, delay: float = 0.7):
    """
    Візуалізує BFS або DFS, фарбуючи вузли від темного до світлого
    залежно від порядку відвідування.
    Якщо animate=True — показує кроки один за одним (потрібна інтерактивність matplotlib).
    """
    # Скидаємо базовий колір перед кожним запуском
    def reset_colors(node: Optional[Node]):
        if node is None:
            return
        node.color = "#87CEEB"  # skyblue
        reset_colors(node.left)
        reset_colors(node.right)

    reset_colors(root)

    order = bfs_iterative(root) if mode.lower() == "bfs" else dfs_iterative(root)
    shades = make_shades(base_hex, len(order), lighten_to="#FFFFFF")

    if animate:
        # Крок за кроком
        for i, node in enumerate(order, start=1):
            node.color = shades[i-1]
            draw_tree(root, title=f"{mode.upper()} — крок {i}/{len(order)}")
            plt.pause(delay)  # невелика пауза між кадрами
        return

    # Разова візуалізація з кінцевими кольорами
    colorize_by_order(order, base_hex=base_hex)
    draw_tree(root, title=f"{mode.upper()} — порядок обходу за відтінками")


if __name__ == "__main__":
    tree = make_sample_tree()

    # Візуалізація BFS (разова)
    visualize_traversal(tree, mode="bfs", base_hex="#1296F0", animate=False)

    # Візуалізація DFS (анімація кроків, опційно)
    visualize_traversal(tree, mode="dfs", base_hex="#1296F0", animate=False)
