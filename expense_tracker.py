import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime

# --- Конфигурация ---
DATA_FILE = 'expenses.json'
CATEGORIES = ["Еда", "Транспорт", "Развлечения", "Жильё", "Здоровье", "Прочее"]
DATE_FORMAT = "%Y-%m-%d"


class ExpenseTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("800x600")
        
        self.expenses = self.load_data()
        
        # --- Виджеты ---
        self.create_widgets()
        self.update_treeview()
        
    def create_widgets(self):
        # Фрейм для ввода данных (Форма)
        frame_input = tk.LabelFrame(self.root, text="Добавить расход")
        frame_input.pack(pady=10, fill='x')
        
        tk.Label(frame_input, text="Сумма:").grid(row=0, column=0, padx=5)
        self.entry_amount = tk.Entry(frame_input)
        self.entry_amount.grid(row=0, column=1, padx=5)
        
        tk.Label(frame_input, text="Категория:").grid(row=0, column=2, padx=5)
        self.combo_category = ttk.Combobox(frame_input, values=CATEGORIES)
        self.combo_category.current(0)
        self.combo_category.grid(row=0, column=3, padx=5)
        
        tk.Label(frame_input, text="Дата:").grid(row=0, column=4, padx=5)
        self.entry_date = tk.Entry(frame_input)
        self.entry_date.insert(0, datetime.now().strftime(DATE_FORMAT))
        self.entry_date.grid(row=0, column=5, padx=5)
        
        btn_add = tk.Button(frame_input, text="Добавить расход", command=self.add_expense)
        btn_add.grid(row=0, column=6, padx=10)
        
        # Таблица расходов (Treeview)
        columns = ("id", "date", "category", "amount")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        
        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="Дата")
        self.tree.heading("category", text="Категория")
        self.tree.heading("amount", text="Сумма")
        
        self.tree.column("id", width=30)
        self.tree.column("date", width=120)
        self.tree.column("category", width=150)
        self.tree.column("amount", width=100)
        
        self.tree.pack(fill='both', expand=True, pady=10)
        
        # Фрейм для кнопок действий (Фильтр и Сумма)
        frame_actions = tk.Frame(self.root)
        frame_actions.pack(pady=5)
        
        btn_filter = tk.Button(frame_actions, text="Фильтр", command=self.filter_expenses)
        btn_filter.pack(side='left', padx=5)
        
        btn_sum = tk.Button(frame_actions, text="Сумма за период", command=self.sum_period)
        btn_sum.pack(side='left', padx=5)
    
    def validate_input(self):
        amount_str = self.entry_amount.get().strip()
        category = self.combo_category.get()
        date_str = self.entry_date.get().strip()
        
        if not amount_str or not category or not date_str:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены.")
            return False, None, None, None

        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError("Сумма должна быть больше нуля.")
            date = datetime.strptime(date_str, DATE_FORMAT).date()
            return True, amount, category, date.strftime(DATE_FORMAT)
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            return False, None, None, None

    def add_expense(self):
        is_valid, amount, category, date = self.validate_input()
        if not is_valid:
            return

        expense = {
            "id": len(self.expenses) + 1,
            "date": date,
            "category": category,
            "amount": amount,
            "note": "" # Можно добавить позже при желании
        }
        
        self.expenses.append(expense)
        self.save_data()
        self.update_treeview()
        
        # Очистка полей после добавления (кроме даты)
        self.entry_amount.delete(0, 'end')
    
    def update_treeview(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
            
        for exp in self.expenses:
            self.tree.insert("", 'end', values=(exp["id"], exp["date"], exp["category"], f"{exp['amount']:.2f}"))
    
    def filter_expenses(self):
        cat = simpledialog.askstring("Фильтр", "Введите категорию для фильтрации (или оставьте пустым):", parent=self.root)
        
        if cat is None: # Пользователь нажал Отмена
            return

        filtered = [e for e in self.expenses if not cat or e["category"].lower() == cat.lower()]
        
        for i in self.tree.get_children():
            self.tree.delete(i)
            
        for exp in filtered:
            self.tree.insert("", 'end', values=(exp["id"], exp["date"], exp["category"], f"{exp['amount']:.2f}"))
    
    def sum_period(self):
        start_date_str = simpledialog.askstring("Период", "Введите начальную дату (ГГГГ-ММ-ДД):", parent=self.root)
        
        if not start_date_str:
            return

        try:
            start_date = datetime.strptime(start_date_str, DATE_FORMAT).date()
            
            end_date_str = simpledialog.askstring("Период", "Введите конечную дату (ГГГГ-ММ-ДД):", parent=self.root)
            
            if not end_date_str:
                return

            end_date = datetime.strptime(end_date_str, DATE_FORMAT).date()
            
            total = sum(e["amount"] for e in self.expenses if start_date <= datetime.strptime(e["date"], DATE_FORMAT).date() <= end_date)
            
            messagebox.showinfo("Итог", f"Сумма расходов с {start_date} по {end_date}: {total:.2f} ₽")
            
        except ValueError:
            messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД.")
    
    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def save_data(self):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=4)


if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()
