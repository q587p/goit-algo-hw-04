#!/usr/bin/env python3
from __future__ import annotations

import argparse
import turtle
import math


def koch_segment(t: turtle.Turtle, length: float, depth: int) -> None:
    if depth == 0:
        t.forward(length)
        return
    length /= 3.0
    koch_segment(t, length, depth - 1)
    t.left(60)
    koch_segment(t, length, depth - 1)
    t.right(120)
    koch_segment(t, length, depth - 1)
    t.left(60)
    koch_segment(t, length, depth - 1)


def koch_snowflake(depth: int, size: int = 400) -> None:
    screen = turtle.Screen()
    screen.title(f"Koch Snowflake — depth {depth}")
    t = turtle.Turtle(visible=False)
    t.speed(0)
    t.penup()

    # Розміщуємо фігуру приблизно по центру
    h = math.sqrt(3) * size / 2
    t.setpos(-size / 2, -h / 3)
    t.pendown()
    t.showturtle()

    for _ in range(3):
        koch_segment(t, size, depth)
        t.right(120)

    t.hideturtle()
    screen.mainloop()


def main():
    ap = argparse.ArgumentParser(description="Візуалізація фракталу «Сніжинка Коха».")
    ap.add_argument(
        "-d", "--depth", type=int, default=3, help="Рівень рекурсії (0..7 рекомендовано)"
    )
    args = ap.parse_args()
    depth = max(0, min(args.depth, 7))
    koch_snowflake(depth)


if __name__ == "__main__":
    main()
