#!/usr/bin/env python3
from __future__ import annotations

import argparse
import shutil
from pathlib import Path
import sys
from typing import Iterable

NO_EXT_DIR = "_noext"


def iter_files_recursive(root: Path) -> Iterable[Path]:
    """
    Рекурсивно ітерується по всіх файлах усередині директорії root.
    Папки пропускає, симлінки намагається розрізняти як є.
    """
    try:
        for entry in root.iterdir():
            # Якщо це папка — спускаємося глибше
            if entry.is_dir():
                yield from iter_files_recursive(entry)
            elif entry.is_file():
                yield entry
            else:
                # Напр., битий симлінк або спецфайл — пропускаємо
                continue
    except PermissionError as e:
        print(f"[WARN] Немає доступу до: {root} ({e})", file=sys.stderr)
    except FileNotFoundError as e:
        print(f"[WARN] Файл/тека зникли під час обходу: {root} ({e})", file=sys.stderr)


def dest_subdir_for(file_path: Path, dest_root: Path) -> Path:
    """
    Повертає піддиректорію в каталозі призначення за розширенням файлу.
    .txt -> dest_root/txt,  без розширення -> dest_root/_noext
    """
    ext = file_path.suffix.lower().lstrip(".")
    sub = ext if ext else NO_EXT_DIR
    return dest_root / sub


def copy_and_sort(src_root: Path, dest_root: Path) -> None:
    """
    Рекурсивно копіює всі файли з src_root у dest_root, розкладаючи
    їх за піддиректоріями відповідно до розширення.
    """
    if not src_root.exists():
        raise FileNotFoundError(f"Вихідна тека не існує: {src_root}")
    if not src_root.is_dir():
        raise NotADirectoryError(f"Вихідний шлях не є текою: {src_root}")

    # Захист від копіювання самого себе в себе
    try:
        src_real = src_root.resolve()
        dest_real = dest_root.resolve()
        if dest_real == src_real or str(dest_real).startswith(str(src_real) + str(Path().anchor)):
            # Якщо dest всередині src — це призведе до нескінченного розростання
            raise ValueError("Тека призначення не повинна бути всередині вихідної теки.")
    except FileNotFoundError:
        # dest може ще не існувати — це нормально
        pass

    # Створюємо корінь призначення
    dest_root.mkdir(parents=True, exist_ok=True)

    files_copied = 0
    for file in iter_files_recursive(src_root):
        subdir = dest_subdir_for(file, dest_root)
        try:
            subdir.mkdir(parents=True, exist_ok=True)
            target = subdir / file.name
            # Якщо існує конфлікт — додаємо суфікс (1), (2), …
            final_target = unique_target_path(target)
            shutil.copy2(file, final_target)
            files_copied += 1
        except PermissionError as e:
            print(f"[WARN] Немає прав читання/запису: {file} → {subdir} ({e})", file=sys.stderr)
        except OSError as e:
            print(f"[WARN] Помилка копіювання: {file} → {subdir} ({e})", file=sys.stderr)

    print(f"[OK] Скопійовано файлів: {files_copied}")
    print(f"[OK] Результат: {dest_root}")


def unique_target_path(p: Path) -> Path:
    """Якщо файл існує, повертає шлях з суфіксом (1), (2), …"""
    if not p.exists():
        return p
    stem, suffix = p.stem, p.suffix
    i = 1
    while True:
        candidate = p.with_name(f"{stem} ({i}){suffix}")
        if not candidate.exists():
            return candidate
        i += 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Рекурсивно копіює файли і сортує їх за розширеннями."
    )
    parser.add_argument("src", type=Path, help="Шлях до вихідної директорії")
    parser.add_argument(
        "dst",
        nargs="?",
        default=Path("dist"),
        type=Path,
        help="Шлях до директорії призначення (за замовчуванням: ./dist)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        copy_and_sort(args.src, args.dst)
    except Exception as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
