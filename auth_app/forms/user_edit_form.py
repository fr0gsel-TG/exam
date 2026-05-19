import tkinter as tk
from tkinter import ttk, messagebox

from db.database import ROLES
from models.user import User


class UserEditForm:
    """Форма добавления и редактирования пользователя (модальное окно)."""

    def __init__(self, parent, db, on_save, user=None):
        self.db = db
        self.on_save = on_save
        self.user = user
        self.is_edit_mode = user is not None

        self.window = tk.Toplevel(parent)
        self.window.title(
            "Редактировать пользователя" if self.is_edit_mode else "Добавить пользователя"
        )
        self.window.resizable(False, False)
        self.window.grab_set()  # Модальное окно

        self._build_ui()
        if self.is_edit_mode:
            self._fill_fields()
        self.login_entry.focus()

    # ─── Интерфейс ────────────────────────────────────────────────────────────

    def _build_ui(self):
        form_frame = tk.Frame(self.window, padx=20, pady=15)
        form_frame.pack(fill=tk.BOTH, expand=True)
        form_frame.columnconfigure(1, weight=1)

        # Логин
        tk.Label(form_frame, text="Логин:", anchor="e").grid(
            row=0, column=0, sticky="e", pady=6)
        self.login_entry = tk.Entry(form_frame, width=28)
        self.login_entry.grid(row=0, column=1, sticky="ew", padx=(10, 0))

        # Пароль
        tk.Label(form_frame, text="Пароль:", anchor="e").grid(
            row=1, column=0, sticky="e", pady=6)
        self.password_entry = tk.Entry(form_frame, width=28, show="*")
        self.password_entry.grid(row=1, column=1, sticky="ew", padx=(10, 0))

        # Роль
        tk.Label(form_frame, text="Роль:", anchor="e").grid(
            row=2, column=0, sticky="e", pady=6)
        self.role_box = ttk.Combobox(form_frame, values=ROLES, width=26, state="readonly")
        self.role_box.grid(row=2, column=1, sticky="ew", padx=(10, 0))
        self.role_box.set(ROLES[1])  # По умолчанию «Пользователь»

        # Чекбокс блокировки — только при редактировании
        if self.is_edit_mode:
            tk.Label(form_frame, text="Заблокирован:", anchor="e").grid(
                row=3, column=0, sticky="e", pady=6)
            self.blocked_var = tk.BooleanVar()
            tk.Checkbutton(form_frame, variable=self.blocked_var).grid(
                row=3, column=1, sticky="w", padx=(10, 0))

        # Кнопки (TAB-порядок определяется порядком создания виджетов)
        button_frame = tk.Frame(self.window, pady=10)
        button_frame.pack()

        tk.Button(button_frame, text="Сохранить", width=14,
                  command=self._save).pack(side=tk.LEFT, padx=6)
        tk.Button(button_frame, text="Отмена", width=14,
                  command=self.window.destroy).pack(side=tk.LEFT, padx=6)

    def _fill_fields(self):
        self.login_entry.insert(0, self.user.login)
        self.password_entry.insert(0, self.user.password)
        self.role_box.set(self.user.role)
        if self.is_edit_mode:
            self.blocked_var.set(self.user.is_blocked)

    # ─── Валидация и сохранение ───────────────────────────────────────────────

    def _validate(self):
        login    = self.login_entry.get().strip()
        password = self.password_entry.get().strip()
        role     = self.role_box.get()

        if not login:
            messagebox.showerror("Ошибка ввода",
                                 "Поле «Логин» не может быть пустым.\n"
                                 "Введите логин пользователя.",
                                 parent=self.window)
            self.login_entry.focus()
            return None

        if not password:
            messagebox.showerror("Ошибка ввода",
                                 "Поле «Пароль» не может быть пустым.\n"
                                 "Введите пароль пользователя.",
                                 parent=self.window)
            self.password_entry.focus()
            return None

        if not role:
            messagebox.showerror("Ошибка ввода",
                                 "Выберите роль пользователя из списка.",
                                 parent=self.window)
            return None

        # Проверка уникальности логина в базе данных
        exclude_id = self.user.id if self.is_edit_mode else None
        try:
            if self.db.login_exists(login, exclude_id=exclude_id):
                messagebox.showerror(
                    "Ошибка",
                    f"Пользователь с логином «{login}» уже существует.\n"
                    "Введите другой логин.",
                    parent=self.window
                )
                self.login_entry.focus()
                return None
        except Exception as e:
            messagebox.showerror("Непредвиденная ошибка", f"Ошибка:\n{e}",
                                 parent=self.window)
            return None

        is_blocked      = self.blocked_var.get() if self.is_edit_mode else False
        failed_attempts = self.user.failed_attempts if self.is_edit_mode else 0

        return User(
            id=self.user.id if self.is_edit_mode else None,
            login=login,
            password=password,
            role=role,
            is_blocked=is_blocked,
            failed_attempts=failed_attempts
        )

    def _save(self):
        user = self._validate()
        if user is None:
            return

        try:
            if self.is_edit_mode:
                self.db.update_user(user)
            else:
                self.db.add_user(user)
        except Exception as e:
            messagebox.showerror("Непредвиденная ошибка",
                                 f"Не удалось сохранить данные:\n{e}",
                                 parent=self.window)
            return

        self.on_save()
        self.window.destroy()
