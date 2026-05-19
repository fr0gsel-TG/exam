import tkinter as tk


class UserDashboard:
    """Рабочий стол для роли «Пользователь»."""

    def __init__(self, root, user, on_logout):
        self.root = root
        self.on_logout = on_logout

        self.root.title(f"Рабочий стол — {user.login}")
        self.root.minsize(400, 300)
        self.root.protocol("WM_DELETE_WINDOW", self._logout)

        self._build_ui(user)

    def _build_ui(self, user):
        frame = tk.Frame(self.root, padx=30, pady=30)
        frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(frame, text=f"Добро пожаловать, {user.login}!",
                 font=("Arial", 14, "bold")).pack(pady=(0, 10))
        tk.Label(frame, text=f"Роль: {user.role}",
                 font=("Arial", 11)).pack()
        tk.Label(frame,
                 text="Здесь будет рабочее пространство пользователя.",
                 fg="gray").pack(pady=20)

        tk.Button(frame, text="🚪 Выйти", width=15,
                  command=self._logout).pack()

    def _logout(self):
        self.root.destroy()
        self.on_logout()
