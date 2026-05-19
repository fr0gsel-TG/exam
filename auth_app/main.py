import tkinter as tk
from forms.login_form import LoginForm

if __name__ == "__main__":
    root = tk.Tk()
    app = LoginForm(root)
    root.mainloop()
