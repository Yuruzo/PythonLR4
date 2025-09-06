#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
from array import array
from pathlib import Path
from typing import List

# -------------------------------
# Задание 1: Кольцевая дорога (27-99, досрок ЕГЭ-2022)
# Алгоритм O(N) с пересчетом при сдвиге центра (учет левой/правой половины кольца).
# -------------------------------

def solve_ring_min_cost(weights):
    """
    weights: array('I') длиной N (веса/выпуска мусора в пунктах 0..N-1).
    Возвращает (best_index_1_based, min_cost).
    """
    N = len(weights)
    if N == 0:
        return 1, 0
    if N == 1:
        return 1, 0

    half = N // 2
    odd = (N % 2 == 1)

    # Для центра i = 0: задаем, сколько элементов справа/слева считаем по минимальному расстоянию
    K_right = half
    K_left = half if odd else (half - 1)

    # Суммы масс справа/слева без центра
    S_right = 0  # индексы 1..K_right
    for k in range(1, K_right + 1):
        S_right += weights[(0 + k) % N]

    S_left = 0   # индексы 1..K_left
    for k in range(1, K_left + 1):
        S_left += weights[(0 - k) % N]

    # Начальная стоимость C при центре в 0
    C = 0
    for k in range(1, K_right + 1):
        C += weights[(0 + k) % N] * k
    for k in range(1, K_left + 1):
        C += weights[(0 - k) % N] * k

    min_cost = C
    min_pos = 0  # 0-based

    # Перебор центров i = 0..N-1 с пересчетом
    for i in range(0, N - 1):
        if odd:
            # Нечетное N: коррекция учитывает уходящий с левой границы элемент и текущий
            C = C + S_left - S_right + weights[i] - weights[(i - half) % N]
        else:
            # Четное N: противоположная точка целиком на правой стороне
            C = C + S_left - S_right + weights[i]

        # Обновление сумм S_right и S_left при переходе i -> i+1
        out_r = weights[(i + 1) % N]
        in_r = weights[(i + K_right + 1) % N]
        S_right = S_right - out_r + in_r

        out_l = weights[(i - K_left) % N]
        in_l = weights[i % N]
        S_left = S_left - out_l + in_l

        if C < min_cost:
            min_cost = C
            min_pos = (i + 1) % N

    return (min_pos + 1, min_cost)


def read_task1_file(path):
    """
    Читает файл формата:
      N
      w1
      w2
      ...
      wN
    Возвращает array('I') длины N.
    """
    with open(path, 'r', encoding='utf-8') as f:
        first = f.readline()
        while first is not None and first.strip() == '':
            first = f.readline()
        if not first:
            raise ValueError(f'Пустой файл: {path}')
        N = int(first.strip())
        arr = array('I')
        for _ in range(N):
            line = f.readline()
            while line is not None and line.strip() == '':
                line = f.readline()
            if not line:
                raise ValueError(f'Ожидалось {N} строк с весами, найден конец файла: {path}')
            val = int(line.strip())
            if val < 0:
                val = 0
            arr.append(val)
        return arr


def task1_solve_and_print(fileA='27-99a.txt', fileB='27-99b.txt'):
    """
    Решает задание 1 по двум файлам и печатает два числа:
    - оптимальный номер для файла A
    - оптимальный номер для файла B
    """
    arrA = read_task1_file(fileA)
    arrB = read_task1_file(fileB)

    idxA, _ = solve_ring_min_cost(arrA)
    idxB, _ = solve_ring_min_cost(arrB)

    print(f'{idxA} {idxB}')


# -------------------------------
# Задание 2. Фильтр строк: «можно составить АП»
# Реализация по предоставленному образцу: вычисляется шаг d = (max - min)/(m-1),
# проверяется попадание каждого элемента в сетку позиций {0..m-1} без коллизий.
# -------------------------------

def can_rearrange_to_ap(nums: List[int]) -> bool:
    m = len(nums)
    if m <= 2:
        return True
    mn = min(nums)
    mx = max(nums)
    diff_total = mx - mn
    steps = m - 1
    if diff_total % steps != 0:
        return False
    d = diff_total // steps
    if d == 0:
        return all(x == mn for x in nums)
    seen = [False] * m
    for x in nums:
        dx = x - mn
        if dx % d != 0:
            return False
        k = dx // d
        if k < 0 or k >= m or seen[k]:
            return False
        seen[k] = True
    return True


def task2_generate_and_filter(input_path: Path, output_path: Path) -> None:
    demo_lines = [
        "3 5 1",
        "1 2 4",
        "7 7 7",
        "2 4 6 8 10",
        "1 1 3",
        "10 0 -10 -20",
        "5 1 3 9",
    ]
    # Создаем/перезаписываем входной файл демо-набором
    with input_path.open("w", encoding="utf-8") as f:
        for line in demo_lines:
            f.write(line + "\n")

    # Фильтруем строки и записываем те, что можно переставить в АП
    with input_path.open("r", encoding="utf-8") as fin, \
         output_path.open("w", encoding="utf-8") as fout:
        for line in fin:
            line = line.strip()
            if not line:
                continue
            try:
                nums = list(map(int, line.split()))
            except ValueError:
                continue
            if can_rearrange_to_ap(nums):
                fout.write(line + "\n")


# -------------------------------
# Задание 3: «Видеопосты»
# Жадное разбиение на k непрерывных блоков одинаковой суммы S/k (при sum % k == 0), иначе — «Нет».
# -------------------------------

def task3_partition_equal_sum(in_path='task3.in', out_path='task3.out'):
    """
    Читает (n k) и список из n положительных целых a[i], пытается разбить на k непрерывных блоков равной суммы.
    Пишет результат в out_path. Если in_path отсутствует — создаёт примерный ввод.
    """
    if not os.path.exists(in_path):
        with open(in_path, 'w', encoding='utf-8') as f:
            f.write("6 3\n")
            f.write("3 3 1 4 1 6\n")

    with open(in_path, 'r', encoding='utf-8') as fin:
        first = fin.readline()
        while first is not None and first.strip() == '':
            first = fin.readline()
        if not first:
            raise ValueError('Некорректный input: пустой файл task3.in')
        n_str, k_str = first.split()
        n, k = int(n_str), int(k_str)
        arr_line = fin.readline()
        if not arr_line:
            raise ValueError('Некорректный input: нет второй строки с массивом')
        a = list(map(int, arr_line.split()))
        if len(a) != n:
            raise ValueError(f'Ожидалось {n} чисел, получено {len(a)}')

    total = sum(a)
    with open(out_path, 'w', encoding='utf-8') as fout:
        if total % k != 0:
            fout.write("Нет\n")
            return
        target = total // k
        blocks = []
        acc = 0
        cnt = 0
        for x in a:
            acc += x
            cnt += 1
            if acc == target:
                blocks.append(cnt)
                acc = 0
                cnt = 0
            elif acc > target:
                fout.write("Нет\n")
                return
        if len(blocks) == k and acc == 0:
            fout.write("Да\n")
            fout.write(" ".join(map(str, blocks)) + "\n")
        else:
            fout.write("Нет\n")


# -------------------------------
# Простое меню
# -------------------------------

def main():
    print("Меню:")
    print("1 - Задание 1 (27-99a.txt и 27-99b.txt)")
    print("2 - Задание 2 (прочитать/создать task2.in, создать task2.out)")
    print("3 - Задание 3 (прочитать/создать task3.in, создать task3.out)")
    print("0 - Выход")
    choice = input("Выберите пункт: ").strip()

    try:
        if choice == '1':
            task1_solve_and_print('27-99a.txt', '27-99b.txt')
        elif choice == '2':
            task2_generate_and_filter(Path('task2.in'), Path('task2.out'))
            print("Готово: task2.in создан/перезаписан, task2.out сформирован")
        elif choice == '3':
            task3_partition_equal_sum('task3.in', 'task3.out')
            print("Готово: task3.out сформирован (task3.in создан при отсутствии)")
        elif choice == '0':
            return
        else:
            print("Неизвестный пункт меню")
    except Exception as e:
        print("Ошибка:", e, file=sys.stderr)


if __name__ == '__main__':
    main()
