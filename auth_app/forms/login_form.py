import tkinter as tk
from tkinter import messagebox

from db.database import Database
from forms.captcha_widget import CaptchaWidget
from forms.admin_form import AdminForm
from forms.user_dashboard import UserDashboard


class LoginForm:
    def __init__(self, root):
        self.root = root
        self.root.title("Вход в систему")
        self.root.minsize(420, 500)
        self.root.resizable(False, False)

        try:
            self.db = Database()
        except Exception as e:
            messagebox.showerror("Ошибка подключения",
                                 f"Не удалось подключиться к базе данных:\n{e}")
            self.root.destroy()
            return

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ─── Интерфейс ────────────────────────────────────────────────────────────

    def _build_ui(self):
        frame = tk.Frame(self.root, padx=30, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(frame, text="Авторизация",
                 font=("Arial", 16, "bold")).pack(pady=(0, 20))

        # Поле логина
        tk.Label(frame, text="Логин:", anchor="w").pack(fill=tk.X)
        self.login_entry = tk.Entry(frame, width=36)
        self.login_entry.pack(fill=tk.X, pady=(2, 10))

        # Поле пароля
        tk.Label(frame, text="Пароль:", anchor="w").pack(fill=tk.X)
        self.password_entry = tk.Entry(frame, width=36, show="*")
        self.password_entry.pack(fill=tk.X, pady=(2, 15))

        # Капча
        self.captcha = CaptchaWidget(frame)
        self.captcha.pack(fill=tk.X, pady=(0, 20))

        # Кнопка входа
        self.login_button = tk.Button(frame, text="Войти", width=20, command=self._login)
        self.login_button.pack()

        # TAB-порядок: логин → пароль → кнопка (задаётся порядком создания виджетов)
        self.login_entry.focus()

    # ─── Авторизация ──────────────────────────────────────────────────────────

    def _login(self):
        login    = self.login_entry.get().strip()
        password = self.password_entry.get().strip()

        # Проверка обязательных полей
        if not login:
            messagebox.showerror("Ошибка ввода",
                                 "Поле «Логин» обязательно для заполнения.")
            self.login_entry.focus()
            return
        if not password:
            messagebox.showerror("Ошибка ввода",
                                 "Поле «Пароль» обязательно для заполнения.")
            self.password_entry.focus()
            return

        try:
            user = self.db.get_user_by_login(login)
        except Exception as e:
            messagebox.showerror("Непредвиденная ошибка",
                                 f"Ошибка при обращении к базе данных:\n{e}")
            return

        # Пользователь не найден — сообщаем так же, как при неверном пароле,
        # чтобы не раскрывать существование учётных записей
        if user is None:
            messagebox.showerror(
                "Ошибка авторизации",
                "Вы ввели неверный логин или пароль. "
                "Пожалуйста проверьте ещё раз введенные данные"
            )
            return

        # Проверка блокировки до любых других проверок
        if user.is_blocked:
            messagebox.showerror(
                "Доступ запрещён",
                "Вы заблокированы. Обратитесь к администратору"
            )
            return

        # Проверка капчи
        if not self.captcha.is_solved():
            messagebox.showwarning(
                "Капча не пройдена",
                "Пазл собран неверно. Расставьте фрагменты по порядку: 1 → 2 → 3 → 4."
            )
            self._register_failed_attempt(user)
            return

        # Проверка пароля
        if user.password != password:
            messagebox.showerror(
                "Ошибка авторизации",
                "Вы ввели неверный логин или пароль. "
                "Пожалуйста проверьте ещё раз введенные данные"
            )
            self._register_failed_attempt(user)
            return

        # Успешная авторизация — сбрасываем счётчик ошибок
        try:
            self.db.reset_failed_attempts(user.id)
        except Exception as e:
            messagebox.showerror("Непредвиденная ошибка", f"Ошибка:\n{e}")
            return

        messagebox.showinfo("Успех", "Вы успешно авторизовались")
        self._open_dashboard(user)

    def _register_failed_attempt(self, user):
        """
        Увеличивает счётчик неудачных попыток.
        При достижении 3 блокирует учётную запись.
        """
        try:
            self.db.increment_failed_attempts(user.id)
            updated_user = self.db.get_user_by_login(user.login)
            if updated_user and updated_user.failed_attempts >= 3:
                self.db.block_user(user.id)
                messagebox.showerror(
                    "Доступ запрещён",
                    "Вы заблокированы. Обратитесь к администратору"
                )
                self._clear_fields()
                return
        except Exception as e:
            messagebox.showerror("Непредвиденная ошибка", f"Ошибка:\n{e}")
            return

        # Сбрасываем только пароль и капчу; логин оставляем для удобства
        self.password_entry.delete(0, tk.END)
        self.captcha.reset()

    def _clear_fields(self):
        self.login_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.captcha.reset()

    # ─── Переход на рабочий стол ──────────────────────────────────────────────

    def _open_dashboard(self, user):
        self.root.withdraw()  # Скрываем форму входа
        dashboard = tk.Toplevel(self.root)

        if user.role == "Администратор":
            AdminForm(dashboard, self.db, on_logout=self._show_login)
        else:
            UserDashboard(dashboard, user, on_logout=self._show_login)

    def _show_login(self):
        """Показывает форму входа снова после выхода пользователя."""
        self._clear_fields()
        self.root.deiconify()

    def _on_close(self):
        self.db.close()
        self.root.destroy()
