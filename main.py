import json
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry


# =========================
# knack ЗАДАЧИ
# =========================
class Task:
    def __init__(self, title, description, due_date):
        self.title = title
        self.description = description
        self.due_date = due_date

    def to_dict(self):
        return {
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date
        }

    @staticmethod
    def from_dict(data):
        return Task(data["title"], data["description"], data["due_date"])


# =========================
# МЕНЕДЖЕР ЗАДАЧ
# =========================
class TaskManager:
    def __init__(self, filename="tasks.json"):
        self.filename = filename
        self.tasks = []
        self.load_from_file()

    def add_task(self, task):
        self.tasks.append(task)
        self.save_to_file()

    def update_task(self, index, task):
        self.tasks[index] = task
        self.save_to_file()

    def delete_task(self, index):
        del self.tasks[index]
        self.save_to_file()

    def save_to_file(self):
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in self.tasks], f, ensure_ascii=False, indent=4)

    def load_from_file(self):
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.tasks = [Task.from_dict(item) for item in data]
        except FileNotFoundError:
            self.tasks = []


# =========================
# GUI
# =========================
class TaskApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Менеджер задач")
        self.root.geometry("550x600")
        self.root.configure(bg="#1e1e1e")

        self.manager = TaskManager()
        self.selected_index = None

        self.setup_styles()
        self.create_widgets()
        self.update_task_list()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TLabel", background="#1e1e1e", foreground="white")
        style.configure("TButton", background="#3a3a3a", foreground="white")
        style.configure("TEntry", fieldbackground="#2b2b2b", foreground="white")

    def create_widgets(self):
        frame = ttk.Frame(self.root)
        frame.pack(padx=10, pady=10, fill="x")

        ttk.Label(frame, text="Название").pack(anchor="w")
        self.title_entry = ttk.Entry(frame)
        self.title_entry.pack(fill="x")

        ttk.Label(frame, text="Описание").pack(anchor="w", pady=(10, 0))
        self.desc_text = tk.Text(frame, height=5, bg="#2b2b2b", fg="white", insertbackground="white")
        self.desc_text.pack(fill="x")

        ttk.Label(frame, text="Срок выполнения").pack(anchor="w", pady=(10, 0))
        self.date_entry = DateEntry(frame, date_pattern="dd.mm.yyyy")
        self.date_entry.pack(fill="x")

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10, fill="x")

        ttk.Button(btn_frame, text="Добавить", command=self.add_task).pack(side="left", expand=True)
        ttk.Button(btn_frame, text="Обновить", command=self.update_task).pack(side="left", expand=True)
        ttk.Button(btn_frame, text="Удалить", command=self.delete_task).pack(side="left", expand=True)

        ttk.Label(self.root, text="Список задач").pack(anchor="w", padx=10)
        self.listbox = tk.Listbox(self.root, bg="#2b2b2b", fg="white")
        self.listbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

    def add_task(self):
        task = self.get_task_from_fields()
        if task:
            self.manager.add_task(task)
            self.update_task_list()
            self.clear_fields()

    def update_task(self):
        if self.selected_index is None:
            messagebox.showwarning("Ошибка", "Выберите задачу")
            return
        task = self.get_task_from_fields()
        if task:
            self.manager.update_task(self.selected_index, task)
            self.update_task_list()
            self.clear_fields()

    def delete_task(self):
        if self.selected_index is None:
            messagebox.showwarning("Ошибка", "Выберите задачу")
            return
        self.manager.delete_task(self.selected_index)
        self.update_task_list()
        self.clear_fields()

    def on_select(self, event):
        if not self.listbox.curselection():
            return
        self.selected_index = self.listbox.curselection()[0]
        task = self.manager.tasks[self.selected_index]

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, task.title)

        self.desc_text.delete("1.0", tk.END)
        self.desc_text.insert("1.0", task.description)

        self.date_entry.set_date(task.due_date)

    def get_task_from_fields(self):
        title = self.title_entry.get()
        desc = self.desc_text.get("1.0", tk.END).strip()
        date = self.date_entry.get()

        if not title:
            messagebox.showwarning("Ошибка", "Введите название")
            return None

        return Task(title, desc, date)

    def update_task_list(self):
        self.listbox.delete(0, tk.END)
        for task in self.manager.tasks:
            self.listbox.insert(tk.END, f"{task.title} — до {task.due_date}")

    def clear_fields(self):
        self.title_entry.delete(0, tk.END)
        self.desc_text.delete("1.0", tk.END)
        self.selected_index = None


# =========================
# ЗАПУСК
# =========================
if __name__ == "__main__":
    root = tk.Tk()
    app = TaskApp(root)
    root.mainloop()
