# task_4.py
#!/usr/bin/env python3
"""
Візуалізація бінарної купи (heap) як дерева.
- Базується на коді з завдання: вузли Node з унікальним id, побудова позицій і отрисовка через networkx.
- Підтримка min-heap та max-heap (для max-heap значення інвертуються під час heapify).

Запуск прикладу:
    python task_4.py
"""

import uuid
import heapq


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


# -------------------- Базові структури з завдання -------------------- #

class Node:
    def __init__(self, key, color="skyblue"):
        self.left = None
        self.right = None
        self.val = key
        self.color = color      # колір вузла
        self.id = str(uuid.uuid4())  # унікальний ідентифікатор

def add_edges(graph, node, pos, x=0, y=0, layer=1):
    """
    Рекурсивно додає вершини та ребра у граф, а також координати для візуалізації.
    Вузол позиціонується у (x, y). Діти розносяться ліворуч/праворуч на 1 / 2^layer.
    """
    if node is not None:
        graph.add_node(node.id, color=node.color, label=node.val)
        if node.left:
            graph.add_edge(node.id, node.left.id)
            l = x - 1 / 2 ** layer
            pos[node.left.id] = (l, y - 1)
            add_edges(graph, node.left, pos, x=l, y=y - 1, layer=layer + 1)
        if node.right:
            graph.add_edge(node.id, node.right.id)
            r = x + 1 / 2 ** layer
            pos[node.right.id] = (r, y - 1)
            add_edges(graph, node.right, pos, x=r, y=y - 1, layer=layer + 1)
    return graph

def draw_tree(tree_root, title="Binary Tree / Heap"):
    """
    Малює дерево з кореня tree_root. Кожен вузол відображає своє значення.
    """
    tree = nx.DiGraph()
    pos = {tree_root.id: (0, 0)}
    add_edges(tree, tree_root, pos)

    colors = [node[1]['color'] for node in tree.nodes(data=True)]
    labels = {node[0]: node[1]['label'] for node in tree.nodes(data=True)}

    plt.figure(figsize=(9, 6))
    plt.title(title)
    nx.draw(tree, pos=pos, labels=labels, arrows=False, node_size=2500, node_color=colors)
    plt.axis("off")
    plt.tight_layout()
    plt.show()


# -------------------- Перетворення КУПИ (масиву) у ДЕРЕВО -------------------- #

def heapify_list(data, heap_type: str = "min"):
    """
    Повертає масив-купу:
      - heap_type == "min": стандартна мін-купа (heapq.heapify).
      - heap_type == "max": інвертуємо значення, будуємо мін-купу, потім повертаємо
        відновлені за значенням (без інверсії) елементи у порядку масиву купи.
    Примітка: heapq оперує мін-купою; для макс-купи робимо трюк з -x.
    """
    if not data:
        raise ValueError("Список порожній — нема що візуалізувати.")
    if heap_type not in {"min", "max"}:
        raise ValueError("heap_type має бути 'min' або 'max'.")

    arr = list(data)

    if heap_type == "min":
        heapq.heapify(arr)
        return arr

    # Макс-купа: інвертуємо, heapify, повертаємо у вигляді макс-купного масиву.
    neg = [-x for x in arr]
    heapq.heapify(neg)
    # Тепер neg — мін-купа по інвертованих значеннях. Нам потрібен "масив купи" за нормальними значеннями.
    # Витягувати по одному (heappop) змінить структуру; натомість відбудуємо масив у порядку вузлів.
    # heapq не дає напряму доступу до внутрішньої структури (але вона — список).
    # Віддзеркалюємо назад значення:
    return [-v for v in neg]


def array_to_tree(arr):
    """
    Перетворює масив-купу arr на бінарне дерево з об'єктів Node.
    Використовується індексна формула:
        left(i) = 2*i + 1
        right(i) = 2*i + 2
    Пропуски (None) ігноруються.
    """
    # Створюємо вузли для кожного елемента (None пропускаємо)
    nodes = [None if v is None else Node(v) for v in arr]

    for i, node in enumerate(nodes):
        if node is None:
            continue
        li = 2 * i + 1
        ri = 2 * i + 2
        if li < len(nodes):
            node.left = nodes[li]
        if ri < len(nodes):
            node.right = nodes[ri]

        # Невелике підсвічування рівнів: корінь — блакитний, його діти — світло-зелений і т.д.
        # (Лише косметика: за бажанням можна прибрати)
        node.color = "skyblue"

    # Корінь — перший непорожній елемент
    root = next((n for n in nodes if n is not None), None)
    if root is None:
        raise ValueError("У масиві немає жодного елемента для дерева.")
    return root


def draw_heap(data, heap_type: str = "min", title: str | None = None):
    """
    Повна функція візуалізації бінарної купи:
      1) перетворює список у купу (heapify);
      2) будує дерево з масиву купи;
      3) малює дерево.

    :param data: iterable чисел (наприклад, [7, 4, 9, 1, 3, 8, 5])
    :param heap_type: "min" або "max"
    :param title: заголовок графіка (опційно)
    """
    heap_arr = heapify_list(list(data), heap_type=heap_type)
    root = array_to_tree(heap_arr)
    t = title or f"{heap_type.upper()}-heap як дерево\nМасив купи: {heap_arr}"
    draw_tree(root, title=t)


# -------------------- Демо -------------------- #

if __name__ == "__main__":
    # Початкові дані (довільний список чисел)
    data = [7, 4, 9, 1, 3, 8, 5, 2, 6]

    # Візуалізація мін-купи
    draw_heap(data, heap_type="min", title="Мін-купа з даних")

    # Візуалізація макс-купи
    draw_heap(data, heap_type="max", title="Макс-купа з тих же даних")
