class User:
    def __init__(self, id=None, login="", password="",
                 role="Пользователь", is_blocked=False, failed_attempts=0):
        self.id = id
        self.login = login
        self.password = password
        self.role = role
        self.is_blocked = is_blocked
        self.failed_attempts = failed_attempts
