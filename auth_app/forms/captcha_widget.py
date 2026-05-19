import tkinter as tk
import random

# Размер одной плитки в пикселях
TILE_SIZE = 80

# Цвета и символы плиток, образующих «изображение»
# В правильном порядке [0, 1, 2, 3] стрелки образуют крест, направленный к центру
TILE_COLORS  = ["#E74C3C", "#3498DB", "#2ECC71", "#F39C12"]
TILE_SYMBOLS = ["▶",       "◀",       "▶",       "◀"      ]

# Правильный порядок плиток (верхний-левый → верхний-правый → нижний-левый → нижний-правый)
CORRECT_ORDER = [0, 1, 2, 3]


class CaptchaWidget(tk.LabelFrame):
    """
    Капча-пазл: 4 цветных фрагмента нужно расставить по порядку (1→2→3→4).
    Пользователь кликает две плитки, чтобы обменять их местами.
    Жёлтая рамка — выбранная плитка.
    """

    def __init__(self, parent, **kwargs):
        super().__init__(parent, text="Капча — соберите изображение из фрагментов", **kwargs)
        self._order = []           # текущий порядок: позиция → tile_id
        self._selected_pos = None  # позиция выбранной плитки (или None)
        self._canvases = []

        self._build_ui()
        self.reset()

    # ─── Построение интерфейса ────────────────────────────────────────────────

    def _build_ui(self):
        tk.Label(self, text="Правильный порядок: 1 → 2 → 3 → 4  (по строкам, слева направо)",
                 font=("Arial", 8), fg="gray").pack(pady=(4, 2))

        grid_frame = tk.Frame(self)
        grid_frame.pack()

        for pos in range(4):
            row = pos // 2
            col = pos % 2
            canvas = tk.Canvas(grid_frame, width=TILE_SIZE, height=TILE_SIZE,
                                highlightthickness=3, highlightbackground="#cccccc",
                                cursor="hand2")
            canvas.grid(row=row, column=col, padx=2, pady=2)
            canvas.bind("<Button-1>", lambda e, p=pos: self._on_tile_click(p))
            self._canvases.append(canvas)

        tk.Button(self, text="🔄 Перемешать заново", command=self.reset).pack(pady=(6, 4))

    def _draw_tile(self, canvas, tile_id, selected=False):
        """Отрисовывает плитку с номером tile_id на переданном canvas."""
        canvas.delete("all")
        color = TILE_COLORS[tile_id]

        # Подсветка выбранной плитки жёлтой рамкой
        border_color = "#FFD700" if selected else "#888888"
        canvas.config(highlightbackground=border_color,
                      highlightthickness=4 if selected else 2)

        canvas.create_rectangle(2, 2, TILE_SIZE - 2, TILE_SIZE - 2,
                                 fill=color, outline="")
        # Номер плитки крупным шрифтом
        canvas.create_text(TILE_SIZE // 2, TILE_SIZE // 2,
                            text=str(tile_id + 1),
                            font=("Arial", 30, "bold"), fill="white")

    # ─── Логика капчи ─────────────────────────────────────────────────────────

    def reset(self):
        """Перемешивает плитки случайным образом (гарантированно не в правильном порядке)."""
        self._order = list(range(4))
        self._selected_pos = None
        while self._order == CORRECT_ORDER:
            random.shuffle(self._order)
        random.shuffle(self._order)
        # Пересортировать ещё раз, если вдруг совпало
        while self._order == CORRECT_ORDER:
            random.shuffle(self._order)
        self._refresh()

    def _refresh(self):
        for pos, canvas in enumerate(self._canvases):
            self._draw_tile(canvas, self._order[pos], selected=(pos == self._selected_pos))

    def _on_tile_click(self, pos):
        if self._selected_pos is None:
            # Выбрать плитку
            self._selected_pos = pos
        elif self._selected_pos == pos:
            # Снять выделение повторным кликом на ту же плитку
            self._selected_pos = None
        else:
            # Обменять плитки местами
            self._order[self._selected_pos], self._order[pos] = \
                self._order[pos], self._order[self._selected_pos]
            self._selected_pos = None
        self._refresh()

    def is_solved(self):
        """Возвращает True, если пазл собран в правильном порядке."""
        return self._order == CORRECT_ORDER
