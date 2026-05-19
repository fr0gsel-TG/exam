import tkinter as tk
from tkinter import ttk, messagebox

from forms.user_edit_form import UserEditForm


class AdminForm:
    def __init__(self, root, db, on_logout):
        self.root = root
        self.db = db
        self.on_logout = on_logout

        self.root.title("Рабочий стол — Администратор")
        self.root.minsize(700, 450)
        self.root.protocol("WM_DELETE_WINDOW", self._logout)

        self._build_ui()
        self._load_users()

    # ─── Интерфейс ────────────────────────────────────────────────────────────

    def _build_ui(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        self._build_toolbar()
        self._build_table()
        self._build_statusbar()

    def _build_toolbar(self):
        toolbar = tk.Frame(self.root, pady=6)
        toolbar.grid(row=0, column=0, sticky="ew", padx=10)

        tk.Button(toolbar, text="➕ Добавить",       width=14,
                  command=self._add_user).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="✏️ Редактировать",  width=16,
                  command=self._edit_user).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="🔓 Снять блокировку", width=18,
                  command=self._unblock_user).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="🚪 Выйти",          width=10,
                  command=self._logout).pack(side=tk.RIGHT, padx=2)

    def _build_table(self):
        table_frame = tk.Frame(self.root)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        columns = ("id", "login", "role", "status", "attempts")
        self.users_table = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.users_table.heading("id",       text="ID")
        self.users_table.heading("login",    text="Логин")
        self.users_table.heading("role",     text="Роль")
        self.users_table.heading("status",   text="Статус")
        self.users_table.heading("attempts", text="Попыток")

        self.users_table.column("id",       width=50,  stretch=False)
        self.users_table.column("login",    width=200)
        self.users_table.column("role",     width=150)
        self.users_table.column("status",   width=140)
        self.users_table.column("attempts", width=80,  stretch=False)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL,
                                  command=self.users_table.yview)
        self.users_table.configure(yscrollcommand=scrollbar.set)

        self.users_table.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def _build_statusbar(self):
        self.status_label = tk.Label(self.root, text="", anchor="w",
                                     relief=tk.SUNKEN, padx=5)
        self.status_label.grid(row=2, column=0, sticky="ew")

    # ─── Данные ───────────────────────────────────────────────────────────────

    def _load_users(self):
        for row in self.users_table.get_children():
            self.users_table.delete(row)

        try:
            users = self.db.get_all_users()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить пользователей:\n{e}")
            return

        for user in users:
            status = "🔒 Заблокирован" if user.is_blocked else "✅ Активен"
            self.users_table.insert("", tk.END, values=(
                user.id, user.login, user.role, status, user.failed_attempts
            ))

        self.status_label.config(text=f"Пользователей в системе: {len(users)}")

    # ─── Действия ─────────────────────────────────────────────────────────────

    def _get_selected_user(self):
        """Возвращает (id, login) выбранного пользователя или (None, None)."""
        selected = self.users_table.selection()
        if not selected:
            messagebox.showwarning("Предупреждение",
                                   "Выберите пользователя из списка.")
            return None, None
        values = self.users_table.item(selected[0])["values"]
        return values[0], values[1]

    def _add_user(self):
        UserEditForm(self.root, self.db, on_save=self._load_users)

    def _edit_user(self):
        user_id, _ = self._get_selected_user()
        if user_id is None:
            return

        try:
            all_users = self.db.get_all_users()
            user = next((u for u in all_users if u.id == user_id), None)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные:\n{e}")
            return

        if user is None:
            return
        UserEditForm(self.root, self.db, on_save=self._load_users, user=user)

    def _unblock_user(self):
        user_id, login = self._get_selected_user()
        if user_id is None:
            return

        confirmed = messagebox.askyesno(
            "Снятие блокировки",
            f"Снять блокировку с пользователя «{login}» и сбросить счётчик ошибок?"
        )
        if not confirmed:
            return

        try:
            all_users = self.db.get_all_users()
            user = next((u for u in all_users if u.id == user_id), None)
            if user is None:
                return
            user.is_blocked = False
            user.failed_attempts = 0
            self.db.update_user(user)
            self._load_users()
            messagebox.showinfo("Готово",
                                f"Блокировка с пользователя «{login}» снята.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось снять блокировку:\n{e}")

    def _logout(self):
        self.root.destroy()
        self.on_logout()
