#!/usr/bin/env python3
"""
████ ПОСМОТРЕЛ — ПРОИГРАЛ ████

Ниже спрятаны другие состояния систем. Смысл практики — угадать закономерность
по показанным состояниям. Поэтому читать этот код нельзя. А запускать — можно и нужно.

    python check.py              проверить всё, что есть в answers.py
    python check.py --task t3    одну задачу
    python check.py --list       условия задач
    python check.py --report     таблица попыток (сдать вместе с answers.py)
"""
import ast, json, operator, re, sys, time
from pathlib import Path

import z3

import tasks

State = tuple[int, ...]

REACHABLE: dict[str, list[State]] = {
    "t1": [(0, 1), (3, 7), (6, 13), (8, 17), (12, 25), (20, 41),
           (38, 77), (46, 93), (51, 103), (57, 115), (68, 137), (500, 1001)],
    "t2": [(10, 0), (1, 9), (3, 7), (6, 4), (8, 2)],
    "t3": [(0, 1), (12, 13), (16, 17), (22, 23), (100, 101),
           (36, 37), (68, 69), (70, 71), (86, 87), (146, 147), (1000, 1001)],
    "t4": [(0, 0), (1, 0), (2, 1), (8, 28), (10, 45), (12, 66),
           (14, 91), (15, 105), (16, 120), (17, 136), (20, 190), (25, 300), (100, 4950)],
    "t5": [(3, 0, 0), (0, 3, 0), (0, 1, 2), (1, 0, 2)],
    "t6": [(0, 0, 0), (0, 3, 3), (5, 5, 0), (3, 4, 1), (10, 12, 2), (1, 1, 0),
           (3, 7, 4), (7, 14, 7), (8, 10, 2), (11, 13, 2), (11, 15, 4), (29, 150, 121), (66, 116, 50),
           (67, 110, 43), (102, 137, 35), (113, 136, 23)],
    "t7": [(0, 0), (0, 4), (1, 1), (5, 5), (4, 100), (2, 40), (5, 77),
           (0, 15), (0, 16), (2, 11), (2, 48), (3, 5), (3, 31), (4, 13), (4, 31), (4, 78), (4, 101), (5, 1000)],
    "t8": [(0, 0), (2, 1), (1, 2), (8, 4), (4, 8), (10, 11), (9, 9),
           (5, 10), (6, 12), (7, 5), (7, 14), (16, 8), (22, 17), (64, 107), (115, 77), (129, 150), (145, 101)],
    "t9": [(0, 0), (1, 3), (2, 10), (3, 9), (5, 25), (4, 12), (4, 20), (6, 24),
           (23, 115), (33, 131), (33, 137), (35, 117), (36, 134), (100, 300), (100, 500)],
    "t10": [(0, 0), (1, 1), (3, 3), (0, 2), (3, 9), (2, 2), (1, 3), (3, 21),
            (0, 10), (0, 14), (0, 16), (0, 56), (1, 81), (1, 105), (2, 6), (2, 10), (2, 28), (2, 92)],
}

UNREACHABLE: dict[str, list[State]] = {
    "t1": [(-1, -1), (-2, -3), (0, 0), (1, 0), (0, -1), (5, 4), (9, 7), (10, 11), (14, 14), (3, 8),
           (-29, 195), (-15, -15), (-3, -5), (-1, 2), (0, -2), (0, 2), (0, 4), (1, -1), (2, 4), (2, 7), (3, 4),
           (4, 7), (4, 12), (5, 13), (6, 14), (9, 20), (41, 160), (118, -8), (-100, -199), (500, 1000)],
    "t2": [(11, -1), (12, -2), (-1, 11), (-2, 12), (0, 0), (0, 1), (9, -1), (7, 11), (10, 3), (4, 5),
           (-6, 16), (-5, 15), (-4, 14), (-3, 13), (0, -2), (0, -1), (0, 8), (1, 0), (1, 10), (1, 11), (2, 6),
           (3, 2), (3, 17), (4, 7), (5, 21), (6, 5), (8, 3), (8, 4), (13, -3), (14, -4), (15, -5), (16, -6),
           (20, 20), (69, 83), (167, 167), (174, 69), (100, -90), (-90, 100)],
    "t3": [(-2, -1), (-4, -3), (1, 2), (3, 4), (5, 6), (0, 0), (0, -1), (11, 12), (10, 9), (5, 10),
           (-22, 111), (-6, -5), (0, -2), (0, 2), (2, 0), (3, 3), (4, 6), (5, 8), (6, 1), (7, 7), (7, 8),
           (9, 10), (12, 12), (13, 14), (15, 15), (15, 16), (17, 18), (17, 19), (18, 14), (19, 20), (22, 7),
           (23, 24), (41, 167), (69, -36), (174, 118), (-100, -99), (999, 1000), (1000, 1003)],
    "t4": [(-1, 1), (-2, 3), (-3, 6), (0, 1), (0, -1), (2, -1), (1, 3), (7, 9), (2, 15), (5, 11),
           (-6, 21), (-5, 15), (-4, 10), (0, -2), (0, 2), (1, -1), (1, 2), (3, 0), (3, 6), (4, 7), (4, 9),
           (5, 7), (6, 9), (7, 16), (18, 1), (24, 8), (83, 181), (146, 13), (174, 195), (181, 153),
           (-10, 55), (-100, 5050), (100, 4951), (20, 191)],
    "t5": [(-1, 2, 2), (-1, 1, 3), (2, 2, -1), (1, 3, -1), (0, 4, -1), (0, 0, 0), (0, 0, 1), (0, 1, 0),
           (2, -1, 2), (4, 13, 7), (1, 1, 2),
           (-43, -15, -36), (-5, 6, 2), (-4, 1, 6), (-2, 2, 3), (-1, 0, 4), (-1, 3, 1), (-1, 4, 0), (0, -2, 5),
           (0, -1, 4), (0, 0, 2), (0, 0, 18), (0, 1, 1), (0, 3, -1), (0, 5, -2), (1, -1, 3), (1, 0, 0),
           (1, 0, 3), (1, 2, 2), (3, -1, 1), (3, 0, -1), (3, 1, -1), (3, 1, 0), (4, -1, 0), (4, 0, -1),
           (4, 1, 1), (4, 3, -4), (4, 5, -6), (6, 69, 181), (8, -6, 1), (9, 0, -6), (10, 16, 23), (18, 16, 1),
           (69, 195, -29), (111, 34, 69), (100, -50, -47), (-50, 100, -47), (-47, -50, 100)],
    "t6": [(-1, -1, 0), (-1, 0, 1), (0, -1, -1), (1, 0, -1), (8, 7, -1), (0, 0, 1), (0, 1, 0), (5, 13, 1),
           (4, 14, 11), (2, 5, 2),
           (-6, 12, 18), (-5, 7, 12), (-2, -2, 0), (-2, -1, 1), (-2, 0, 2), (-2, 21, 23), (-1, 4, 6),
           (0, -2, -2), (0, -2, 0), (0, -1, 0), (0, 13, 10), (1, -1, -2), (1, 0, 0), (1, 16, 18), (2, 0, -2),
           (2, 5, 1), (3, 5, 1), (3, 5, 4), (6, 15, 4), (8, 11, 1), (10, 6, -4), (12, 22, 9), (13, -1, 188),
           (13, 14, 2), (15, 13, -2), (16, 14, -2), (22, 3, 8), (41, 20, 27), (48, 13, 6), (153, 146, 62),
           (-100, 0, 100), (100, 0, -100), (500, 999, 500)],
    "t7": [(-1, 0), (-1, -1), (-2, 11), (1, 0), (2, -1), (4, 3), (6, 6), (6, 8), (7, 13), (12, 14),
           (-50, -50), (-5, 12), (-3, 0), (-3, 14), (-2, 0), (-2, 4), (-1, 1), (-1, 4), (-1, 7), (-1, 8),
           (-1, 11), (-1, 14), (0, -2), (0, -1), (1, -6), (1, -1), (3, -3), (5, 3), (6, 7), (6, 9), (6, 14),
           (6, 97), (7, 7), (7, 12), (8, 17), (9, 10), (160, 76), (174, 6), (6, 1000), (-1, 1000), (5, 4)],
    "t8": [(-1, 1), (1, -1), (-3, 0), (0, -3), (1, 1), (2, 2), (2, 3), (9, 3), (3, 9), (13, 5), (11, 9),
           (-4, 4), (-2, -1), (-2, 2), (-1, -2), (0, 3), (0, 9), (2, -2), (3, 0), (3, 2), (3, 4), (4, 3),
           (6, 0), (6, 5), (6, 41), (8, 12), (8, 22), (10, 6), (13, 7), (14, 1), (14, 6), (14, 20), (17, 17),
           (18, 3), (18, 11), (19, 15), (27, 160), (104, -22), (181, 76), (-3, -3), (100, 49), (49, 100),
           (100, 102)],
    "t9": [(-1, -1), (-1, 1), (1, -1), (1, 1), (1, 4), (2, 7), (2, 9), (3, 10), (5, 9), (3, 17), (7, 7),
           (-5, 11), (-4, 0), (-2, 0), (0, -4), (0, -2), (0, 2), (0, 16), (1, 10), (2, 0), (2, 12), (3, 12),
           (3, 14), (3, 19), (4, 10), (4, 11), (4, 13), (5, 13), (5, 16), (5, 18), (6, 15), (6, 21), (7, 22),
           (18, 0), (22, 12), (24, 0), (27, 13), (41, 27), (48, -1), (111, 97), (-1, -3), (-1, -5), (-2, -8),
           (100, 299), (100, 502), (100, 401)],
    "t10": [(-1, 1), (-1, -1), (1, -1), (0, 1), (0, 3), (1, 2), (2, 1), (2, 0), (4, 4), (4, 6), (5, 5),
            (2, 9),
            (-22, 181), (-5, 5), (-4, 0), (-4, 6), (-3, -1), (-3, 3), (-2, 0), (-1, 11), (-1, 16), (0, -4),
            (0, -2), (0, 5), (0, 11), (0, 21), (1, -5), (1, -3), (1, 4), (2, -2), (2, 3), (2, 11), (2, 21),
            (2, 23), (3, -3), (3, 10), (4, 2), (4, 8), (4, 18), (5, 7), (5, 21), (6, 6), (12, 16), (76, 174),
            (104, 76), (132, 34), (0, 1001), (3, 1000), (4, 1000), (-2, 1000)],
}


class Bad(Exception):
    pass


# ----------------------------------------------------------------- разбор формулы

_CMP = {ast.Eq: operator.eq, ast.Lt: operator.lt, ast.LtE: operator.le,
        ast.Gt: operator.gt, ast.GtE: operator.ge}
_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Mod: operator.mod}
SYNTAX = "разрешены: and, сравнения (== < <= > >=), + - * %, целые числа, переменные задачи"


def _z3(node, e):
    if isinstance(node, ast.BoolOp):
        if isinstance(node.op, ast.Or):
            raise Bad("дизъюнкция (`or`) запрещена — " + SYNTAX)
        return z3.And(*[_z3(x, e) for x in node.values])
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        raise Bad("`not` запрещён: отрицание конъюнкции — это дизъюнкция. Перепишите сравнение, "
                  "например not (x < 3) → x >= 3")
    if isinstance(node, ast.UnaryOp) and type(node.op) in (ast.USub, ast.UAdd):
        return (-1 if isinstance(node.op, ast.USub) else 1) * _z3(node.operand, e)
    if isinstance(node, ast.Compare):
        left, parts = _z3(node.left, e), []
        for op, right in zip(node.ops, node.comparators):
            if isinstance(op, ast.NotEq):
                raise Bad("`!=` запрещён: x != c — это (x < c or x > c), то есть дизъюнкция")
            if type(op) not in _CMP:
                raise Bad(SYNTAX)
            r = _z3(right, e)
            parts.append(_CMP[type(op)](left, r))
            left = r
        return parts[0] if len(parts) == 1 else z3.And(*parts)
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
        l, r = _z3(node.left, e), _z3(node.right, e)
        if isinstance(node.op, ast.Mod) and not z3.is_int_value(r):
            raise Bad("справа от % должно стоять число")
        return _BIN[type(node.op)](l, r)
    if isinstance(node, ast.Name):
        if node.id not in e:
            raise Bad(f"неизвестное имя {node.id!r}; переменные задачи: {', '.join(e)}")
        return e[node.id]
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return z3.IntVal(node.value)
    raise Bad(SYNTAX)


def parse(text, t):
    """Строка (выражение Python) -> Z3."""
    try:
        f = _z3(ast.parse(text.strip(), mode="eval").body, {n: z3.Int(n) for n in t.vars})
    except SyntaxError as ex:
        raise Bad(f"не разбирается как выражение: {ex.msg}")
    if not z3.is_bool(f):
        raise Bad("F должна быть условием (сравнением или конъюнкцией сравнений), а не числом")
    return f


def atoms(e):
    return sum(atoms(c) for c in e.children()) if z3.is_and(e) else 1


# ----------------------------------------------------------------- Z3

def sat(f):
    """Модель формулы или None; unknown считаем ошибкой."""
    s = z3.Solver()
    s.set("timeout", 10000)
    r = s.check(f)
    if r == z3.unknown:
        raise Bad("Z3 не успел за 10 с — упростите формулу")
    return s.model() if r == z3.sat else None


def state_cube(t, vals: State):
    return z3.And(*[z3.Int(n) == v for n, v in zip(t.vars, vals)])


def fmt(t, vals):
    return "(" + ", ".join(f"{n}={v}" for n, v in zip(t.vars, vals)) + ")"


# ----------------------------------------------------------------- проверка

def check(t, text):
    """(None | сообщение об ошибке, число атомов)."""
    F = parse(text, t)
    size = atoms(F)
    for s in t.shown:
        if sat(z3.And(F, state_cube(t, s))) is None:
            return f"СЛИШКОМ СИЛЬНОЕ: F ложна в показанном состоянии {fmt(t, s)}", size
    for s in REACHABLE[t.id]:
        if sat(z3.And(F, state_cube(t, s))) is None:
            return f"СЛИШКОМ СИЛЬНОЕ: система бывает в {fmt(t, s)}, а F там ложна", size
    for s in UNREACHABLE[t.id]:
        if sat(z3.And(F, state_cube(t, s))) is not None:
            return f"СЛИШКОМ СЛАБОЕ: F верна в {fmt(t, s)}, а система там никогда не бывает", size
    return None, size


# ----------------------------------------------------------------- попытки и отчёт

LOG = Path(__file__).with_name("attempts.log")


def load_log():
    try:
        return json.loads(LOG.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def attempt(log, tid, text):
    """Номер попытки; новая отличающаяся формула добавляется в журнал."""
    key = re.sub(r"\s+", " ", text.strip())
    lst = log.setdefault(tid, [])
    for i, ent in enumerate(lst):
        if ent["f"] == key:
            return i + 1
    lst.append({"f": key, "t": time.strftime("%Y-%m-%d %H:%M")})
    return len(lst)


def load_answers():
    try:
        from answers import ANSWERS
        return ANSWERS
    except ImportError:
        return {}


def run(t, text):
    """(ok, сообщение, число атомов)."""
    try:
        problem, size = check(t, text)
        return problem is None, problem or "OK", size
    except Bad as ex:
        return False, str(ex), None


def show_list():
    for t in tasks.TASKS:
        print(f"\n{t.id}  переменные: {', '.join(t.vars)}")
        print(f"  система бывала в: {', '.join(fmt(t, s) for s in t.shown)}")


def report(answers, log):
    print("| Задача | Формула | Попыток | Итог |\n|---|---|---:|---|")
    total = 0
    for t in tasks.TASKS:
        text = answers.get(t.id, "")
        if not text.strip():
            print(f"| {t.id} | — | — | нет ответа |")
            continue
        n = attempt(log, t.id, text)
        total += n
        ok, msg, _ = run(t, text)
        print(f"| {t.id} | `{text.strip()}` | {n} | {'OK' if ok else msg.split(':')[0].strip().lower()} |")
    print(f"\nВсего попыток: {total}")


def main():
    args = sys.argv[1:]
    if "--list" in args:
        return show_list()
    answers = load_answers()
    if "--report" in args:
        return report(answers, load_log())
    only = args[args.index("--task") + 1] if "--task" in args else None
    if only and only not in tasks.BY_ID:
        sys.exit(f"нет задачи {only!r}; есть: {', '.join(tasks.BY_ID)}")
    log = load_log()
    solved = attempts = 0
    for t in tasks.TASKS:
        text = answers.get(t.id, "")
        if only and t.id != only:
            continue
        if not text.strip():
            print(f"{t.id}  — нет ответа")
            continue
        n = attempt(log, t.id, text)
        ok, msg, size = run(t, text)
        if not ok:
            print(f"{t.id}  [попытка {n}]  ✗ {msg}")
            continue
        solved, attempts = solved + 1, attempts + n
        print(f"{t.id}  [попытка {n}]  ✓  ({size} атом(а/ов))")
        next(e for e in log[t.id] if e["f"] == re.sub(r"\s+", " ", text.strip())).setdefault("solved", n)
    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    if not only:
        print(f"\nРешено {solved}/{len(tasks.TASKS)}; попыток в решённых: {attempts}")


if __name__ == "__main__":
    main()
