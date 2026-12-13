import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import os

FILE_NAME = "finance_tracker.txt"


# ---------------- INITIALIZE TEXT FILE ----------------

def init_file():
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            file.write("ID|Date|Category|Description|Amount\n")


# ---------------- READ DATA ----------------

def read_data():
    init_file()
    transactions = []

    with open(FILE_NAME, "r", encoding="utf-8") as file:
        lines = file.readlines()[1:]

        for line in lines:
            parts = line.rstrip("\n").split("|")

            if len(parts) == 5:
                transactions.append(parts)

    return transactions

# ---------------- SAVE DATA ----------------

def save_data(transactions):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        file.write("ID|Date|Category|Description|Amount\n")

        for row in transactions:
            file.write("|".join(row) + "\n")

# ---------------- ADD TRANSACTION ----------------

def add_transaction():
    try:
        raw_amt = float(entry_amount.get())

        if raw_amt <= 0:
            messagebox.showerror("Error", "Enter a valid amount!")
            return

        cat = combo_category.get()
        desc = entry_desc.get().strip()

        if cat not in ["Income", "Expense"]:
            messagebox.showerror("Error", "Select a category!")
            return

        if not desc:
            messagebox.showerror("Error", "Enter description!")
            return

        amt = abs(raw_amt) if cat == "Income" else -abs(raw_amt)

        transactions = read_data()

        new_id = max(
            [int(row[0]) for row in transactions],
            default=0
        ) + 1

        date_str = datetime.now().strftime("%Y-%m-%d")

        transactions.append([
            str(new_id),
            date_str,
            cat,
            desc.replace("|", "/"),
            str(amt)
        ])

        save_data(transactions)

        refresh_data()
        clear_inputs()

        messagebox.showinfo(
            "Success",
            "Transaction added successfully!"
        )

    except ValueError:
        messagebox.showerror("Error", "Enter a valid number!")

# ---------------- UPDATE TRANSACTION ----------------

def update_transaction():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning("Selection", "Select a record!")
        return

    transaction_id = str(tree.item(selected[0])["text"])

    try:
        raw_amt = float(entry_amount.get())

        if raw_amt <= 0:
            messagebox.showerror("Error", "Enter a valid amount!")
            return

        cat = combo_category.get()
        desc = entry_desc.get().strip()

        if cat not in ["Income", "Expense"]:
            messagebox.showerror("Error", "Select a category!")
            return

        if not desc:
            messagebox.showerror("Error", "Enter description!")
            return

        amt = abs(raw_amt) if cat == "Income" else -abs(raw_amt)

        transactions = read_data()

        for row in transactions:
            if row[0] == transaction_id:
                row[2] = cat
                row[3] = desc.replace("|", "/")
                row[4] = str(amt)
                break

        save_data(transactions)

        refresh_data()
        clear_inputs()

        messagebox.showinfo(
            "Success",
            "Transaction updated successfully!"
        )

    except ValueError:
        messagebox.showerror("Error", "Update failed!")

# ---------------- DELETE TRANSACTION ----------------

def delete_transaction():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning("Selection", "Select a record!")
        return

    transaction_id = str(tree.item(selected[0])["text"])

    confirm = messagebox.askyesno(
        "Confirm",
        "Are you sure you want to delete this transaction?"
    )

    if confirm:
        transactions = read_data()

        transactions = [
            row for row in transactions
            if row[0] != transaction_id
        ]

        save_data(transactions)

        refresh_data()
        clear_inputs()

        messagebox.showinfo(
            "Success",
            "Transaction deleted successfully!"
        )

# ---------------- SELECT TRANSACTION ----------------

def on_tree_select(event):
    selected = tree.selection()

    if selected:
        item = tree.item(selected[0])
        values = item["values"]

        entry_amount.delete(0, tk.END)
        entry_amount.insert(0, abs(float(values[3])))

        combo_category.set(values[1])

        entry_desc.delete(0, tk.END)
        entry_desc.insert(0, values[2])

# ---------------- CLEAR INPUTS ----------------

def clear_inputs():
    entry_amount.delete(0, tk.END)
    entry_desc.delete(0, tk.END)

    combo_category.current(0)

    for item in tree.selection():
        tree.selection_remove(item)

# ---------------- REFRESH DATA ----------------

def refresh_data():
    for row in tree.get_children():
        tree.delete(row)

    transactions = read_data()

    total_inc = 0.0
    total_exp = 0.0

    for row in reversed(transactions):
        tree.insert(
            "",
            tk.END,
            text=row[0],
            values=(
                row[1],
                row[2],
                row[3],
                f"{float(row[4]):.2f}"
            )
        )

        amt = float(row[4])

        if amt > 0:
            total_inc += amt
        else:
            total_exp += abs(amt)

    balance = total_inc - total_exp

    lbl_inc.config(
        text=f"Total Income: ₹{total_inc:.2f}"
    )

    lbl_exp.config(
        text=f"Total Expense: ₹{total_exp:.2f}"
    )

    lbl_bal.config(
        text=f"Current Balance: ₹{balance:.2f}",
        fg="#27ae60" if balance >= 0 else "#e74c3c"
    )

# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("Finance Manager")
root.geometry("900x700")
root.configure(bg="#f0f2f5")

# ---------------- FONT SETTINGS ----------------

C_BOLD = ("Arial", 10, "bold")
C_REG = ("Arial", 10)

# ---------------- TRANSACTION DETAILS ----------------

f1 = tk.LabelFrame(
    root,
    text=" Transaction Details ",
    padx=15,
    pady=15,
    font=C_BOLD,
    bg="white"
)

f1.pack(fill="x", padx=25, pady=10)


# Amount

tk.Label(
    f1,
    text="பணம்:",
    bg="white",
    font=C_REG
).grid(row=0, column=0)

entry_amount = tk.Entry(
    f1,
    width=15,
    font=C_REG
)

entry_amount.grid(row=0, column=1, padx=5)


# Category

tk.Label(
    f1,
    text="வகை:",
    bg="white",
    font=C_REG
).grid(row=0, column=2)

combo_category = ttk.Combobox(
    f1,
    values=["வரவு ( + )", "செலவு ( - )"],
    width=15,
    font=C_REG,
    state="readonly"
)

combo_category.grid(row=0, column=3, padx=5)
combo_category.current(0)


# Description

tk.Label(
    f1,
    text="விளக்கம்:",
    bg="white",
    font=C_REG
).grid(row=1, column=0, pady=10)

entry_desc = tk.Entry(
    f1,
    width=40,
    font=C_REG
)

entry_desc.grid(
    row=1,
    column=1,
    columnspan=2,
    padx=5
)

# ---------------- BUTTONS ----------------

bf = tk.Frame(f1, bg="white")
bf.grid(row=2, column=0, columnspan=4, pady=5)

tk.Button(
    bf,
    text="ADD",
    command=add_transaction,
    bg="#3498db",
    fg="white",
    width=10,
    font=C_BOLD
).pack(side="left", padx=5)

tk.Button(
    bf,
    text="UPDATE",
    command=update_transaction,
    bg="#f39c12",
    fg="white",
    width=10,
    font=C_BOLD
).pack(side="left", padx=5)


tk.Button(
    bf,
    text="DELETE",
    command=delete_transaction,
    bg="#e74c3c",
    fg="white",
    width=10,
    font=C_BOLD
).pack(side="left", padx=5)


tk.Button(
    bf,
    text="CLEAR",
    command=clear_inputs,
    bg="#7f8c8d",
    fg="white",
    width=10,
    font=C_BOLD
).pack(side="left", padx=5)


# ---------------- TRANSACTION HISTORY ----------------

f2 = tk.LabelFrame(
    root,
    text=" Transaction History ",
    padx=10,
    pady=10,
    bg="white",
    font=C_BOLD
)

f2.pack(fill="both", expand=True, padx=25, pady=10)


style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    font=C_REG,
    rowheight=28
)

style.configure(
    "Treeview.Heading",
    font=C_BOLD,
    background="#3498db",
    foreground="white"
)


cols = ("தேதி", "வகை ", "விளக்கம் ", "பணம்")

tree = ttk.Treeview(
    f2,
    columns=cols,
    show="headings",
    height=10
)

for c in cols:
    tree.heading(c, text=c)
    tree.column(c, width=180, anchor="center")

tree.pack(fill="both", expand=True)

tree.bind("<<TreeviewSelect>>", on_tree_select)


# ---------------- FINANCIAL OVERVIEW ----------------

f3 = tk.LabelFrame(
    root,
    text=" Financial Overview ",
    padx=15,
    pady=15,
    bg="white",
    font=C_BOLD
)

f3.pack(fill="x", padx=25, pady=15)


lbl_inc = tk.Label(
    f3,
    text="மொத்த வருமானம்: ₹0.00",
    fg="#27ae60",
    bg="white",
    font=C_BOLD
)

lbl_inc.pack(side="left", expand=True)


lbl_exp = tk.Label(
    f3,
    text="மொத்த செலவு: ₹0.00",
    fg="#e74c3c",
    bg="white",
    font=C_BOLD
)

lbl_exp.pack(side="left", expand=True)


lbl_bal = tk.Label(
    f3,
    text="Balance: ₹0.00",
    font=("Arial", 12, "bold"),
    bg="white"
)

lbl_bal.pack(side="left", expand=True)


# ---------------- RUN APPLICATION ----------------

init_file()
refresh_data()

root.mainloop()