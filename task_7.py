# task_7.py
#!/usr/bin/env python3
"""
Завдання 7. Метод Монте-Карло для кидків двох кубиків.

Функціонал:
- Імітувати N кидків двох кубиків (рівноймовірні 1..6).
- Порахувати частоти сум 2..12, оцінити ймовірності (Monte Carlo).
- Порівняти з аналітичними ймовірностями (класичні 36 комбінацій).
- Вивести таблицю у консоль, намалювати стовпчиковий графік.
- (Опційно) зберегти CSV/PNG/README з результатами.

Запуск прикладів:
    python task_7.py
    python task_7.py --rolls 1_000_000 --seed 42 --save csv png readme
"""

from __future__ import annotations
import argparse
import random
from collections import Counter
from typing import Dict, List, Tuple

# Графіка (використовуємо matplotlib, як у попередніх завданнях)
try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError as e:
    plt = None  # дозволимо запуск без графіки, якщо пакет не встановлено


# ---------- Аналітичні ймовірності для суми двох кубиків ----------
def analytic_probs() -> Dict[int, float]:
    """
    Повертає словник {сума: ймовірність} для ідеальних кубиків.
    Відомий розподіл: кількість способів отримати суму s з 2 кубиків.
    """
    ways = {2:1, 3:2, 4:3, 5:4, 6:5, 7:6, 8:5, 9:4, 10:3, 11:2, 12:1}
    total = 36
    return {s: w / total for s, w in ways.items()}


# ---------- Монте-Карло симуляція ----------
def simulate_dice(rolls: int, seed: int | None = None) -> Tuple[Dict[int, int], Dict[int, float]]:
    """
    Імітує 'rolls' кидків двох кубиків. Повертає:
      counts: {сума: кількість},
      probs_mc: {сума: оцінка ймовірності (частка)}.
    """
    rng = random.Random(seed)
    counts = Counter()
    for _ in range(rolls):
        s = rng.randint(1, 6) + rng.randint(1, 6)
        counts[s] += 1

    probs_mc = {s: counts[s] / rolls for s in range(2, 13)}
    return counts, probs_mc


# ---------- Порівняння: абсолютні відхилення та χ^2 (опційно) ----------
def compare(mc: Dict[int, float], an: Dict[int, float]) -> Dict[int, float]:
    """Повертає |mc - an| для кожної суми."""
    return {s: abs(mc.get(s, 0.0) - an.get(s, 0.0)) for s in range(2, 13)}


# ---------- Табличний вивід ----------
def print_table(counts: Dict[int, int], probs_mc: Dict[int, float], probs_an: Dict[int, float], rolls: int) -> None:
    print(f"\nКидків: {rolls:,}")
    print(f"{'Сума':>4} | {'К-ть':>8} | {'MC %':>7} | {'Аналіт. %':>10} | {'|Δ| п.п.':>8}")
    print("-" * 46)
    diffs = compare(probs_mc, probs_an)
    for s in range(2, 13):
        mc_p = probs_mc[s] * 100
        an_p = probs_an[s] * 100
        d_pp = abs(mc_p - an_p)
        print(f"{s:>4} | {counts.get(s,0):>8} | {mc_p:7.2f} | {an_p:10.2f} | {d_pp:8.2f}")
    max_diff = max(diffs.values())
    print("-" * 46)
    print(f"Макс. абсолютне відхилення: {max_diff*100:.2f} п.п.\n")


# ---------- Збереження CSV / графіка / README ----------
def save_csv(path: str, counts: Dict[int, int], probs_mc: Dict[int, float], probs_an: Dict[int, float], rolls: int) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write("sum,count,mc_prob,analytic_prob\n")
        for s in range(2, 13):
            f.write(f"{s},{counts.get(s,0)},{probs_mc[s]:.6f},{probs_an[s]:.6f}\n")
    print(f"[OK] CSV збережено: {path}")

def save_plot(path: str, probs_mc: Dict[int, float], probs_an: Dict[int, float]) -> None:
    if plt is None:
        print("[WARN] matplotlib не встановлено — графік не збережено.")
        return
    x = list(range(2, 13))
    mc = [probs_mc[s] * 100 for s in x]
    an = [probs_an[s] * 100 for s in x]

    plt.figure(figsize=(9, 5))
    width = 0.4
    # два набори стовпців з невеликим зсувом
    plt.bar([xi - width/2 for xi in x], mc, width=width, label="Monte Carlo")
    plt.bar([xi + width/2 for xi in x], an, width=width, label="Аналітична")
    plt.xticks(x)
    plt.xlabel("Сума на двох кубиках")
    plt.ylabel("Ймовірність, %")
    plt.title("Розподіл сум (Monte Carlo vs Аналітичний)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[OK] Графік збережено: {path}")

def save_readme(path: str, rolls: int, probs_mc: Dict[int, float], probs_an: Dict[int, float]) -> None:
    lines: List[str] = []
    lines.append("# Метод Монте-Карло: кидки двох кубиків\n")
    lines.append(f"- Кількість імітацій: **{rolls:,}**\n")
    lines.append("## Таблиця порівняння\n")
    lines.append("| Сума | Monte Carlo % | Аналітична % | |Δ| (п.п.) |\n")
    lines.append("|:---:|:--------------:|:------------:|:---------:|\n")
    diffs = compare(probs_mc, probs_an)
    for s in range(2, 13):
        lines.append(f"| {s} | {probs_mc[s]*100:6.2f} | {probs_an[s]*100:6.2f} | {abs(probs_mc[s]-probs_an[s])*100:6.2f} |\n")
    lines.append("\n### Висновки\n")
    lines.append(
        "- Емпіричні (Monte Carlo) ймовірності збігаються з аналітичними з малою похибкою, "
        "яка спадає зі зростанням кількості кидків (закон великих чисел).\n"
        "- Найімовірніша сума — **7** (~16.67%), найменш імовірні — **2** та **12** (~2.78%).\n"
        "- Різниця між сусідніми сумами відображає кількість комбінацій (1..6..1 з 36 можливих).\n"
    )
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(f"[OK] README збережено: {path}")


# ---------- CLI ----------
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Monte Carlo для двох кубиків")
    p.add_argument("--rolls", type=int, default=200_000, help="кількість імітацій (за замовчуванням 200_000)")
    p.add_argument("--seed", type=int, default=None, help="фіксувати генератор для відтворюваності")
    p.add_argument("--save", nargs="*", choices=["csv", "png", "readme"], help="що зберегти: csv/png/readme")
    p.add_argument("--outbase", type=str, default="dice_monte_carlo", help="базове ім'я файлів виводу")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    probs_an = analytic_probs()
    counts, probs_mc = simulate_dice(args.rolls, seed=args.seed)

    # Консольна таблиця
    print_table(counts, probs_mc, probs_an, args.rolls)

    # Збереження артефактів
    if args.save:
        base = args.outbase
        if "csv" in args.save:
            save_csv(base + ".csv", counts, probs_mc, probs_an, args.rolls)
        if "png" in args.save:
            save_plot(base + ".png", probs_mc, probs_an)
        if "readme" in args.save:
            save_readme("readme.md", args.rolls, probs_mc, probs_an)

    # Показ графіка на екрані (якщо є matplotlib і користувач не тільки зберігає)
    if plt is not None and (not args.save or "png" not in args.save):
        x = list(range(2, 13))
        mc = [probs_mc[s] * 100 for s in x]
        an = [probs_an[s] * 100 for s in x]
        plt.figure(figsize=(9, 5))
        width = 0.4
        plt.bar([xi - width/2 for xi in x], mc, width=width, label="Monte Carlo")
        plt.bar([xi + width/2 for xi in x], an, width=width, label="Аналітична")
        plt.xticks(x)
        plt.xlabel("Сума")
        plt.ylabel("Ймовірність, %")
        plt.title(f"Monte Carlo vs Аналітична (кидань: {args.rolls:,})")
        plt.legend()
        plt.tight_layout()
        plt.show()


if __name__ == "__main__":
    main()
