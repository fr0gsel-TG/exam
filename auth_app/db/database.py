import sqlite3
import os
from models.user import User

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "app.db")

ROLES = ["Администратор", "Пользователь"]


class Database:
    def __init__(self):
        self.connection = sqlite3.connect(DB_PATH)
        self._create_tables()
        self._seed_admin()

    def _create_tables(self):
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS Пользователи (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                login           TEXT    NOT NULL UNIQUE,
                password        TEXT    NOT NULL,
                role            TEXT    NOT NULL DEFAULT 'Пользователь',
                is_blocked      INTEGER NOT NULL DEFAULT 0,
                failed_attempts INTEGER NOT NULL DEFAULT 0
            )
        """)
        self.connection.commit()

    def _seed_admin(self):
        """Создаёт администратора по умолчанию, если ни одного нет."""
        cursor = self.connection.execute(
            "SELECT COUNT(*) FROM Пользователи WHERE role = 'Администратор'"
        )
        if cursor.fetchone()[0] == 0:
            self.connection.execute(
                "INSERT INTO Пользователи (login, password, role) VALUES (?, ?, ?)",
                ("admin", "admin123", "Администратор")
            )
            self.connection.commit()

    def get_user_by_login(self, login):
        cursor = self.connection.execute(
            "SELECT id, login, password, role, is_blocked, failed_attempts "
            "FROM Пользователи WHERE login = ?",
            (login,)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return User(id=row[0], login=row[1], password=row[2], role=row[3],
                    is_blocked=bool(row[4]), failed_attempts=row[5])

    def get_all_users(self):
        cursor = self.connection.execute(
            "SELECT id, login, password, role, is_blocked, failed_attempts "
            "FROM Пользователи ORDER BY login"
        )
        return [
            User(id=r[0], login=r[1], password=r[2], role=r[3],
                 is_blocked=bool(r[4]), failed_attempts=r[5])
            for r in cursor.fetchall()
        ]

    def add_user(self, user):
        self.connection.execute(
            "INSERT INTO Пользователи (login, password, role, is_blocked, failed_attempts) "
            "VALUES (?, ?, ?, 0, 0)",
            (user.login, user.password, user.role)
        )
        self.connection.commit()

    def update_user(self, user):
        self.connection.execute(
            "UPDATE Пользователи "
            "SET login=?, password=?, role=?, is_blocked=?, failed_attempts=? "
            "WHERE id=?",
            (user.login, user.password, user.role,
             int(user.is_blocked), user.failed_attempts, user.id)
        )
        self.connection.commit()

    def increment_failed_attempts(self, user_id):
        self.connection.execute(
            "UPDATE Пользователи SET failed_attempts = failed_attempts + 1 WHERE id = ?",
            (user_id,)
        )
        self.connection.commit()

    def block_user(self, user_id):
        self.connection.execute(
            "UPDATE Пользователи SET is_blocked = 1 WHERE id = ?",
            (user_id,)
        )
        self.connection.commit()

    def reset_failed_attempts(self, user_id):
        self.connection.execute(
            "UPDATE Пользователи SET failed_attempts = 0 WHERE id = ?",
            (user_id,)
        )
        self.connection.commit()

    def login_exists(self, login, exclude_id=None):
        if exclude_id is not None:
            cursor = self.connection.execute(
                "SELECT COUNT(*) FROM Пользователи WHERE login = ? AND id != ?",
                (login, exclude_id)
            )
        else:
            cursor = self.connection.execute(
                "SELECT COUNT(*) FROM Пользователи WHERE login = ?",
                (login,)
            )
        return cursor.fetchone()[0] > 0

    def close(self):
        self.connection.close()
