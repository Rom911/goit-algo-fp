# task_2.py
# Рекурсивне «дерево з гілочок» (як на прикладі), без зовнішніх бібліотек

# Запуск, наприклад:
# python task_2.py --depth 11 --length 180 --angle 28 --scale 0.72

import argparse
import math
import turtle as T

COLOR = "#7a2d2d"

def draw_tree(t: T.Turtle, length: float, depth: int, angle: float, scale: float):
    if depth == 0 or length <= 1:
        return

    # товщина гілки зменшується з глибиною
    t.pensize(max(1, depth))

    # намалювати «стовбур» поточного рівня
    t.pendown()
    t.forward(length)
    t.penup()

    # позиція та кут на вершині гілки
    x, y = t.pos()
    heading = t.heading()

    # ліва гілка
    t.setpos(x, y)
    t.setheading(heading + angle)
    draw_tree(t, length * scale, depth - 1, angle, scale)

    # права гілка
    t.setpos(x, y)
    t.setheading(heading - angle)
    draw_tree(t, length * scale, depth - 1, angle, scale)

    # повернутися до початку гілки й «спуститися» назад
    t.setpos(x, y)
    t.setheading(heading)
    t.pendown()
    t.backward(length)
    t.penup()

def main():
    p = argparse.ArgumentParser(description="Рекурсивне дерево (лінії)")
    p.add_argument("--depth", type=int, default=10, help="глибина рекурсії")
    p.add_argument("--length", type=int, default=140, help="довжина початкового стовбура")
    p.add_argument("--angle", type=float, default=28, help="кут розгалуження в градусах")
    p.add_argument("--scale", type=float, default=0.72, help="коефіцієнт зменшення довжини гілок")
    args = p.parse_args()

    screen = T.Screen()
    screen.title(f"Дерево (depth={args.depth})")
    screen.setup(width=900, height=800)
    screen.tracer(False)

    t = T.Turtle(visible=False)
    t.color(COLOR)
    t.speed(0)
    t.penup()

    # старт: низ по центру, напрямок вгору
    t.setpos(0, -screen.window_height()//2 + 60)
    t.setheading(90)

    draw_tree(t, args.length, args.depth, args.angle, args.scale)

    screen.tracer(True)
    T.done()

if __name__ == "__main__":
    main()
