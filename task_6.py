# task_6.py
#!/usr/bin/env python3
"""
Завдання 6. Жадібні алгоритми та динамічне програмування.

Маємо словник страв із ціною (cost) та калорійністю (calories) і бюджет.
Потрібно підібрати підмножину страв, не перевищуючи бюджет.

- greedy_algorithm: жадібний підхід — обираємо страви у порядку спадання
  відношення калорій до вартості (calories / cost). Дає швидке, але НЕ завжди
  оптимальне рішення.

- dynamic_programming: класична 0/1-версія задачі «рюкзака» (knapsack) для
  максимізації калорійності при обмеженому бюджеті. Гарантує оптимум.

Запуск прикладу:
    python task_6.py
"""

from __future__ import annotations
from typing import Dict, List, Tuple


# ---------- Вхідні дані з умови ----------
items: Dict[str, Dict[str, int]] = {
    "pizza": {"cost": 50, "calories": 300},
    "hamburger": {"cost": 40, "calories": 250},
    "hot-dog": {"cost": 30, "calories": 200},
    "pepsi": {"cost": 10, "calories": 100},
    "cola": {"cost": 15, "calories": 220},
    "potato": {"cost": 25, "calories": 350},
}


# ---------- ЖАДІБНИЙ АЛГОРИТМ ----------
def greedy_algorithm(items: Dict[str, Dict[str, int]], budget: int) -> Tuple[List[str], int, int]:
    """
    Повертає (список_страв, загальна_ціна, загальні_калорії), обираючи страви
    за спаданням відношення calories/cost, не перевищуючи бюджет.

    Примітка: жадібний підхід НЕ гарантує оптимум для 0/1-випадку.
    """
    # Готуємо список (name, cost, calories, ratio)
    candidates = []
    for name, meta in items.items():
        cost = int(meta["cost"])
        cal = int(meta["calories"])
        if cost <= 0:
            continue
        ratio = cal / cost
        candidates.append((name, cost, cal, ratio))

    # Сортуємо: кращий ratio вище; при рівності — більше калорій, потім менша ціна
    candidates.sort(key=lambda x: (x[3], x[2], -x[1]), reverse=True)

    chosen: List[str] = []
    total_cost = 0
    total_cal = 0
    for name, cost, cal, _ in candidates:
        if total_cost + cost <= budget:
            chosen.append(name)
            total_cost += cost
            total_cal += cal

    return chosen, total_cost, total_cal


# ---------- ДИНАМІЧНЕ ПРОГРАМУВАННЯ (0/1 KNAPSACK) ----------
def dynamic_programming(items: dict[str, dict[str, int]], budget: int) -> tuple[list[str], int, int]:
    """
    Оптимальний підбір страв під бюджет: 0/1-рюкзак (2D DP).
    dp[i][w] — максимум калорій з перших i предметів при бюджеті w.
    take[i][w] — чи беремо i-й предмет (1..i) у оптимальному розв'язку для цього стану.
    """
    names = list(items.keys())
    n = len(names)
    costs = [int(items[nm]["cost"]) for nm in names]
    cals  = [int(items[nm]["calories"]) for nm in names]

    # DP-таблиці
    dp   = [[0] * (budget + 1) for _ in range(n + 1)]
    take = [[False] * (budget + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        ci, vi = costs[i - 1], cals[i - 1]
        for w in range(budget + 1):
            # не беремо i-й
            dp[i][w] = dp[i - 1][w]
            # пробуємо взяти i-й (якщо влазить)
            if ci <= w and dp[i - 1][w - ci] + vi > dp[i][w]:
                dp[i][w] = dp[i - 1][w - ci] + vi
                take[i][w] = True

    # шукаємо найкращий бюджет w* (може бути < budget)
    best_w = max(range(budget + 1), key=lambda w: dp[n][w])

    # відновлення набору
    chosen_idx: list[int] = []
    i, w = n, best_w
    while i > 0:
        if take[i][w]:
            chosen_idx.append(i - 1)
            w -= costs[i - 1]
        i -= 1
    chosen_idx.reverse()

    chosen_names = [names[i] for i in chosen_idx]
    total_cost = sum(costs[i] for i in chosen_idx)
    total_cal  = sum(cals[i]  for i in chosen_idx)
    return chosen_names, total_cost, total_cal


# ---------- Демонстрація ----------
if __name__ == "__main__":
    budget = 100

    g_names, g_cost, g_cal = greedy_algorithm(items, budget)
    print("Жадібний алгоритм:")
    print(f"  Обрано: {g_names}")
    print(f"  Вартість: {g_cost}, Калорійність: {g_cal}")

    d_names, d_cost, d_cal = dynamic_programming(items, budget)
    print("\nДинамічне програмування (оптимум):")
    print(f"  Обрано: {d_names}")
    print(f"  Вартість: {d_cost}, Калорійність: {d_cal}")
