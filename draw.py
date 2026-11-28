#!/usr/bin/env python3
"""Desenha um texto no gráfico de contribuições do GitHub (visão "last year").

Uso:
  python3 draw.py preview          # mostra a grade no terminal
  python3 draw.py commit           # cria os commits retroativos no repo atual

A grade tem 53 colunas (semanas, domingo->sábado) terminando na semana de hoje.
O texto ocupa as linhas domingo..quinta e é alinhado à direita (termina na semana atual).
"""
import datetime as dt
import os
import subprocess
import sys

TEXT = "AVNI TECNOLOGIA"
COMMITS_PER_PIXEL = 25   # alto, para o desenho ficar no verde mais forte
TOP_ROW = 0              # 0 = domingo; texto usa 5 linhas (dom..qui)
LETTER_GAP = 1
WORD_GAP = 2

FONT = {
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "N": ["#.#", "###", "###", "###", "#.#"],
    "I": ["#", "#", "#", "#", "#"],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "E": ["###", "#..", "##.", "#..", "###"],
    "C": [".##", "#..", "#..", "#..", ".##"],
    "O": [".#.", "#.#", "#.#", "#.#", ".#."],
    "L": ["#.", "#.", "#.", "#.", "##"],
    "G": [".##", "#..", "#.#", "#.#", ".##"],
}


def render(text):
    """Retorna lista de colunas; cada coluna é uma lista de 7 bools."""
    cols = []
    words = text.split(" ")
    for wi, word in enumerate(words):
        if wi:
            cols += [[False] * 7 for _ in range(WORD_GAP)]
        for li, ch in enumerate(word):
            if li:
                cols += [[False] * 7 for _ in range(LETTER_GAP)]
            glyph = FONT[ch]
            for x in range(len(glyph[0])):
                col = [False] * 7
                for y in range(5):
                    col[TOP_ROW + y] = glyph[y][x] == "#"
                cols.append(col)
    return cols


def grid_dates(today, ncols):
    """Domingo de cada uma das últimas `ncols` semanas, terminando na semana de hoje."""
    this_sunday = today - dt.timedelta(days=(today.weekday() + 1) % 7)
    return [this_sunday - dt.timedelta(weeks=ncols - 1 - i) for i in range(ncols)]


def pixels(today):
    cols = render(TEXT)
    if len(cols) > 52:
        sys.exit(f"Texto com {len(cols)} colunas; o máximo seguro é 52.")
    sundays = grid_dates(today, len(cols))
    out = []
    for sunday, col in zip(sundays, cols):
        for row, on in enumerate(col):
            day = sunday + dt.timedelta(days=row)
            if on and day <= today:
                out.append(day)
    return cols, out


def preview(today):
    cols, px = pixels(today)
    pad = 53 - len(cols)
    names = ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"]
    for r in range(7):
        line = "." * pad + "".join("█" if c[r] else "·" for c in cols)
        print(f"{names[r]} {line}")
    print(f"\n{len(cols)} colunas de 53, {len(px)} pixels, "
          f"{len(px) * COMMITS_PER_PIXEL} commits. Primeiro dia: {min(px)}, último: {max(px)}")


def commit(today):
    _, px = pixels(today)
    env = dict(os.environ)
    for i, day in enumerate(sorted(px)):
        for n in range(COMMITS_PER_PIXEL):
            stamp = f"{day.isoformat()}T12:{n:02d}:00"
            env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = stamp
            subprocess.run(["git", "commit", "--allow-empty", "-q", "-m", f"pixel {day}"],
                           env=env, check=True)
        print(f"\r{i + 1}/{len(px)} dias", end="", flush=True)
    print()


if __name__ == "__main__":
    today = dt.date.today()
    {"preview": preview, "commit": commit}[sys.argv[1] if len(sys.argv) > 1 else "preview"](today)
